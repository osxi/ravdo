"""Marking a task Done with no telemetry attempt on record reminds the coordinator to record it."""

import contextlib
import copy
import io
import unittest
from unittest.mock import patch

import support
from ravdo import backlog_md, config, telemetry
from ravdo.telemetry import prompt, settings, store

HINT = "telemetry coordinator AB-1"


class DoneTelemetryPromptTest(unittest.TestCase):
    def project(self, *, task_id="AB-1"):
        root = support.mkdtemp()
        folder = root / "backlog/tasks"
        folder.mkdir(parents=True)
        (folder / "ab-1.md").write_text(
            f"---\nid: {task_id}\ntitle: '[X-1] Example'\nstatus: To Do\n"
            "priority: low\ntype: feature\nlabels: [P1]\nmilestone: m-1\n---\n"
            "<!-- AC:BEGIN -->\n- [x] #1 Works\n<!-- AC:END -->\n"
            "<!-- DOD:BEGIN -->\n- [x] #1 Verified\n<!-- DOD:END -->\n"
        )
        return root, config.Config(root, copy.deepcopy(config.DEFAULTS))

    def worker_attempt(self, root, cfg, branch="feat/ab-1-example"):
        """A record with the shape harvest writes: no `source` key, task from the branch."""
        task = settings.load(cfg).task_from_branch(branch)
        store.Store(root).append(
            store.ATTEMPTS,
            {"id": "claude:abc", "kind": "attempt", "provider": "claude", "task": task},
        )

    def edit_done(self, cfg, rc=0, task_id="AB-1"):
        """Run the CLI Done edit (the passthrough path) and return (rc, stderr)."""
        with (
            patch.object(backlog_md.subprocess, "call", return_value=rc),
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            code = backlog_md.passthrough(cfg, ["task", "edit", task_id, "-s", "Done"])
        return code, errors.getvalue()

    def test_done_without_an_attempt_prints_the_coordinator_command(self):
        root, cfg = self.project()
        code, errors = self.edit_done(cfg)
        self.assertEqual(code, 0)
        self.assertIn(HINT, errors)

    def test_done_after_a_worker_attempt_stays_quiet(self):
        root, cfg = self.project()
        self.worker_attempt(root, cfg)
        self.assertNotIn(HINT, self.edit_done(cfg)[1])

    def test_done_after_the_coordinator_command_stays_quiet(self):
        # integration.md step 6 records the slice before step 8 marks it Done.
        root, cfg = self.project()
        self.assertEqual(telemetry.main(["coordinator", "AB-1"], cfg), 0)
        self.assertNotIn(HINT, self.edit_done(cfg)[1])

    def test_a_bare_or_padded_number_prints_the_same_reminders(self):
        # Backlog.md takes `1` and `01` for AB-1, so the edit is saved.
        root, cfg = self.project()
        cfg.data["project"]["prefix"] = "AB"
        task = root / "backlog/tasks/ab-1.md"
        task.write_text(task.read_text().replace("- [x] #1 Verified", "- [ ] #1 Verified"))
        full = self.edit_done(cfg)
        self.assertIn(HINT, full[1])
        self.assertIn("unchecked Definition of Done", full[1])
        for number in ("1", "01", "ab-01"):
            self.assertEqual(self.edit_done(cfg, task_id=number), full, number)

    def test_an_id_the_reminder_cannot_find_does_not_fail_a_saved_edit(self):
        root, cfg = self.project()
        code, errors = self.edit_done(cfg, task_id="999")
        self.assertEqual(code, 0)
        self.assertIn("the edit was saved", errors)
        self.assertNotIn(HINT, errors)

    def test_a_failed_edit_prints_nothing(self):
        root, cfg = self.project()
        code, errors = self.edit_done(cfg, rc=7)
        self.assertEqual(code, 7)
        self.assertNotIn(HINT, errors)

    def test_other_statuses_print_nothing(self):
        root, cfg = self.project()
        with (
            patch.object(backlog_md.subprocess, "call", return_value=0),
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            backlog_md.passthrough(cfg, ["task", "edit", "AB-1", "-s", "In Progress"])
        self.assertNotIn(HINT, errors.getvalue())

    def test_the_protocol_status_update_prints_the_same_reminder(self):
        root, cfg = self.project()
        with (
            patch.object(backlog_md, "_cli_run"),
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            backlog_md.update_status(cfg, "AB-1", "Done")
        self.assertIn(HINT, errors.getvalue())

    def test_padded_board_ids_match_unpadded_attempts(self):
        self.assertEqual(prompt.key("AB-007"), prompt.key("AB-7"))
        self.assertEqual(prompt.key("ab-7"), "AB-7")
        root, cfg = self.project(task_id="AB-007")
        self.worker_attempt(root, cfg, branch="feat/ab-7-example")
        with (
            patch.object(backlog_md.subprocess, "call", return_value=0),
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            backlog_md.passthrough(cfg, ["task", "edit", "AB-007", "-s", "Done"])
        self.assertNotIn("telemetry coordinator", errors.getvalue())

    def test_an_unreadable_telemetry_store_never_fails_the_edit(self):
        root, cfg = self.project()
        cfg.data.setdefault("telemetry", {})["store"] = "no-such-store"
        code, errors = self.edit_done(cfg)
        self.assertEqual(code, 0)
        self.assertNotIn("Traceback", errors)


if __name__ == "__main__":
    unittest.main()
