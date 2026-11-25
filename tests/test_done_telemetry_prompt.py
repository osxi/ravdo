"""Marking a task Done without a worker attempt reminds the coordinator to record the slice."""

import contextlib
import copy
import io
import unittest
from unittest.mock import patch

import support
from ravdo import backlog_md, config
from ravdo.telemetry import store

HINT = "telemetry coordinator AB-1"


class DoneTelemetryPromptTest(unittest.TestCase):
    def project(self, *, status="To Do"):
        root = support.mkdtemp()
        folder = root / "backlog/tasks"
        folder.mkdir(parents=True)
        (folder / "ab-1.md").write_text(
            f"---\nid: AB-1\ntitle: '[X-1] Example'\nstatus: {status}\n"
            "priority: low\ntype: feature\nlabels: [P1]\nmilestone: m-1\n---\n"
            "<!-- AC:BEGIN -->\n- [x] #1 Works\n<!-- AC:END -->\n"
            "<!-- DOD:BEGIN -->\n- [x] #1 Verified\n<!-- DOD:END -->\n"
        )
        return root, config.Config(root, copy.deepcopy(config.DEFAULTS))

    def attempt(self, root, provider="claude", source="session"):
        store.Store(root).append(
            store.ATTEMPTS,
            {
                "id": f"{provider}:x",
                "kind": "attempt",
                "provider": provider,
                "source": source,
                "task": "AB-1",
            },
        )

    def edit_done(self, cfg, rc=0):
        """Run the CLI Done edit (the passthrough path) and return (rc, stderr)."""
        with (
            patch.object(backlog_md.subprocess, "call", return_value=rc),
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            code = backlog_md.passthrough(cfg, ["task", "edit", "AB-1", "-s", "Done"])
        return code, errors.getvalue()

    def test_done_without_a_worker_attempt_prints_the_coordinator_command(self):
        root, cfg = self.project()
        code, errors = self.edit_done(cfg)
        self.assertEqual(code, 0)
        self.assertIn(HINT, errors)

    def test_done_with_a_worker_attempt_stays_quiet(self):
        root, cfg = self.project()
        self.attempt(root)
        self.assertNotIn(HINT, self.edit_done(cfg)[1])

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

    def test_an_unreadable_telemetry_store_never_fails_the_edit(self):
        root, cfg = self.project()
        cfg.data.setdefault("telemetry", {})["store"] = "no-such-store"
        code, errors = self.edit_done(cfg)
        self.assertEqual(code, 0)
        self.assertNotIn("Traceback", errors)


if __name__ == "__main__":
    unittest.main()
