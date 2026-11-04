"""Backlog field conventions warn without blocking existing boards."""

import contextlib
import io
import unittest
from unittest.mock import patch

import support
from ravdo import backlog_md, board, config, task_fields


class TaskFieldsTest(unittest.TestCase):
    def project(self, *, priority="low", kind="", status="To Do", checked=False):
        root = support.mkdtemp()
        folder = root / "backlog/tasks"
        folder.mkdir(parents=True)
        (folder / "ab-1.md").write_text(
            f"---\nid: AB-1\ntitle: '[X-1] Example'\nstatus: {status}\n"
            f"priority: {priority}\ntype: {kind}\nlabels: [P1]\nmilestone: m-1\n---\n"
            "<!-- AC:BEGIN -->\n- [ ] #1 Works\n<!-- AC:END -->\n"
            f"<!-- DOD:BEGIN -->\n- [{'x' if checked else ' '}] #1 Verified\n<!-- DOD:END -->\n"
        )
        return root, config.Config(root, config.DEFAULTS)

    def test_cli_create_derives_priority_and_preserves_explicit_values(self):
        root, cfg = self.project()
        for label, expected in (("P0", "high"), ("P1", "high"), ("P2", "medium"), ("P3", "low")):
            for labels in (
                ["-l", f"size-S,{label}"],
                [f"--labels={label}"],
                ["-l", "size-S", "-l", label],
            ):
                with patch.object(backlog_md.subprocess, "call", return_value=0) as run:
                    self.assertEqual(
                        backlog_md.passthrough(cfg, ["task", "create", "[X-2] New", *labels]), 0
                    )
                self.assertIn("--priority", run.call_args.args[0])
                self.assertIn(expected, run.call_args.args[0])
        for flag in (["--priority", "low"], ["--priority=low"]):
            args = ["task", "create", "[X-2] New", "-l", "P1", *flag]
            with patch.object(backlog_md.subprocess, "call", return_value=0) as run:
                backlog_md.passthrough(cfg, args)
            self.assertEqual(run.call_args.args[0][-len(args) :], args)

    def test_backend_create_derives_priority(self):
        root, cfg = self.project()
        with patch.object(backlog_md, "_cli_run") as run:
            with patch.object(
                backlog_md, "load", side_effect=[{}, {"AB-2": {"title": "[X-2] New"}}]
            ):
                backlog_md.create_task(cfg, {"title": "[X-2] New", "labels": ["P1"]})
        self.assertIn("high", run.call_args.args[1])

    def test_matching_fields_and_archived_tasks_do_not_warn(self):
        root, _ = self.project(priority="high", kind="feature")
        self.assertEqual(backlog_md.field_warnings(root), [])
        root, _ = self.project()
        archive = root / "backlog/archive"
        archive.mkdir()
        (root / "backlog/tasks").rename(archive / "tasks")
        self.assertEqual(backlog_md.field_warnings(root), [])

    def test_option_values_and_delimiter_are_not_labels(self):
        for args in (
            ["[X-2] New", "--description", "--labels=P1"],
            ["[X-2] New", "--", "--labels=P1"],
            ["[X-2] New"],
        ):
            self.assertEqual(task_fields.create_args(args), args)
        self.assertEqual(task_fields.priority(["P3", "P1"]), "high")

    def test_ready_reports_field_warnings_without_failing(self):
        root, _ = self.project()
        with (
            patch.object(board, "milestones", return_value={"m-1"}),
            patch.object(board.records, "proposed", return_value=[]),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            # No milestone files in this fixture: omit that unrelated validation.
            with patch.object(backlog_md, "milestones", return_value=[{"id": "m-1"}]):
                self.assertEqual(board.main([], root), 0)
        self.assertIn("AB-1", errors.getvalue())
        self.assertIn("P1", errors.getvalue())
        self.assertIn("type", errors.getvalue())

    def test_done_warns_only_for_unchecked_dod_after_successful_edit(self):
        for checked in (False, True):
            root, cfg = self.project(status="Done", checked=checked)
            with (
                patch.object(backlog_md, "_cli_run"),
                contextlib.redirect_stderr(io.StringIO()) as errors,
            ):
                backlog_md.update_status(cfg, "AB-1", "Done")
            self.assertEqual("Definition of Done" in errors.getvalue(), not checked)
            with (
                patch.object(backlog_md.subprocess, "call", return_value=7),
                contextlib.redirect_stderr(io.StringIO()) as errors,
            ):
                self.assertEqual(
                    backlog_md.passthrough(cfg, ["task", "edit", "AB-1", "-s", "Done"]), 7
                )
            self.assertEqual(errors.getvalue(), "")
            with (
                patch.object(backlog_md.subprocess, "call", return_value=0),
                contextlib.redirect_stderr(io.StringIO()) as errors,
            ):
                backlog_md.passthrough(
                    cfg, ["task", "edit", "--clear-labels", "--status=Done", "AB-1", "AB-1"]
                )
            self.assertEqual("Definition of Done" in errors.getvalue(), not checked)
