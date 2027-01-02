"""Backlog field conventions warn without blocking existing boards."""

import contextlib
import io
import unittest
from unittest.mock import patch

import support
from ravdo import backlog_md, board, brief, check, config, task_fields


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
                [f"--label={label}"],
                ["--label", label],
                ["--force", "-l", label],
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

    def run_on_board(self, command, argv, root):
        """(exit code, stdout, stderr) of a board command on a fixture with no milestone files."""
        with (
            patch.object(board, "milestones", return_value={"m-1"}),
            patch.object(board.records, "proposed", return_value=[]),
            patch.object(backlog_md, "milestones", return_value=[{"id": "m-1"}]),
            contextlib.redirect_stdout(io.StringIO()) as out,
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            rc = command(argv, root)
        return rc, out.getvalue(), errors.getvalue()

    def test_ready_prints_the_warning_count_and_the_listing_command(self):
        root, _ = self.project()
        for argv in ([], ["--brief"]):
            rc, _, errors = self.run_on_board(board.main, argv, root)
            self.assertEqual(rc, 0)
            self.assertEqual(
                errors.splitlines(),
                ["board warnings: 2 advisory (list them: .ravdo/ravdo ready --warnings)"],
            )

    def test_ready_warnings_prints_every_warning(self):
        root, _ = self.project()
        for argv in (["--warnings"], ["--brief", "--warnings"]):
            rc, _, errors = self.run_on_board(board.main, argv, root)
            self.assertEqual(rc, 0)
            self.assertEqual(
                errors.splitlines(),
                [
                    "board warning: AB-1 priority disagrees with P1 (expected high)",
                    "board warning: AB-1 has no type",
                ],
            )

    def test_tasks_prints_the_warning_count(self):
        root, _ = self.project()
        rc, _, errors = self.run_on_board(brief.tasks_main, [], root)
        self.assertEqual(rc, 0)
        self.assertIn("board warnings: 2 advisory", errors)
        self.assertNotIn("AB-1", errors)

    def test_no_warnings_print_nothing(self):
        root, _ = self.project(priority="high", kind="feature")
        for argv in ([], ["--warnings"]):
            self.assertEqual(self.run_on_board(board.main, argv, root)[2], "")

    def test_board_problems_print_in_full_beside_the_count(self):
        root, _ = self.project(status="Blocked")
        for argv in ([], ["--warnings"], ["--brief"]):
            rc, out, _ = self.run_on_board(board.main, argv, root)
            self.assertEqual(rc, 1)
            self.assertIn("board problem: backlog/tasks/ab-1.md: status 'Blocked'", out)

    def test_check_board_step_prints_the_warning_count(self):
        root, cfg = self.project()
        board_step = dict(check.quick_steps(cfg))["board"]
        rc, _, errors = self.run_on_board(lambda _argv, _root: board_step(), [], root)
        self.assertEqual(rc, 0)
        self.assertIn("board warnings: 2 advisory", errors)
        self.assertNotIn("AB-1", errors)

    def test_a_backend_without_snapshot_counts_and_lists_the_same_way(self):
        answers = {
            "list": {"tasks": []},
            "milestones": {"milestones": []},
            "validate": {"problems": [], "warnings": ["AB-1 has no type"]},
        }

        def call(verb, *args):
            if verb == "snapshot":
                raise board.board_backend.BackendError("unknown verb")
            return answers[verb]

        with patch.object(board.board_backend, "for_root") as for_root:
            for_root.return_value.call = call
            for listed, expected in ((False, "board warnings: 1 advisory"), (True, "AB-1")):
                with contextlib.redirect_stderr(io.StringIO()) as errors:
                    board.snapshot(support.REPO, list_warnings=listed)
                self.assertIn(expected, errors.getvalue())
                self.assertEqual(len(errors.getvalue().splitlines()), 1)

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

    def done_reminders(self, *options):
        _, cfg = self.project(status="Done")
        with (
            patch.object(backlog_md.subprocess, "call", return_value=0),
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            self.assertEqual(backlog_md.passthrough(cfg, ["task", "edit", "AB-1", *options]), 0)
        return errors.getvalue()

    def test_force_does_not_change_the_done_reminders(self):
        plain = self.done_reminders("-s", "Done")
        self.assertIn("Definition of Done", plain)
        for options in (
            ("--force", "-s", "Done"),
            ("-s", "Done", "--force"),
            ("-s", "Done", "--force", "-l", "P3,x"),
        ):
            with self.subTest(options=options):
                self.assertEqual(self.done_reminders(*options), plain)
