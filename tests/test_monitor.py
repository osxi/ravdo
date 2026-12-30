"""Selectable worker status probing leaves readiness and events in core."""

import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import (
    adapter,
    config,
    doctor,
    monitor,
    monitor_herdr,
    worker,
    worker_common,
    worker_launch,
)


class MonitorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        (self.root / ".ravdo").mkdir()
        self.data = config.merge(config.DEFAULTS, {"project": {"name": "synthetic"}})

    def cfg(self, value):
        return config.Config(self.root, config.merge(self.data, {"worker": {"monitor": value}}))

    def test_watch_calls_selected_monitor_and_core_decides_ready(self):
        exe = self.root / "probe"
        exe.write_text("""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
root = Path(os.environ["RAVDO_ROOT"])
if sys.argv[1] == "capabilities":
    print(json.dumps({"protocol": 1, "name": "synthetic", "verbs": ["capabilities", "status"]}))
else:
    (root / "request.json").write_text(json.dumps(json.load(sys.stdin)))
    print('{"status": "idle", "ready": true}')
""")
        exe.chmod(0o755)
        handoff = self.root / "handoff"
        handoff.write_text("HANDOFF COMPLETE\n")
        with (
            patch.object(worker_common, "git_out", side_effect=["1", ""]),
            patch.object(worker_launch.time, "sleep"),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            rc = worker_launch.watch(
                self.cfg("./probe"), "synthetic worker", self.root, handoff, base="trunk"
            )
        self.assertEqual((rc, out.getvalue()), (0, "READY: 1 commits\n"))
        self.assertEqual(
            json.loads((self.root / "request.json").read_text()),
            {"worker": "synthetic worker", "worktree": str(self.root)},
        )

    def test_missing_selection_fails_before_sleep_without_fallback(self):
        with (
            patch.object(monitor_herdr, "status") as probe,
            patch.object(worker_launch.time, "sleep") as sleep,
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            rc = worker.main(self.cfg("missing"), ["watch", "worker", str(self.root), "handoff"])
        self.assertEqual(rc, 1)
        self.assertIn("no ravdo-monitor-missing", err.getvalue())
        probe.assert_not_called()
        sleep.assert_not_called()

    def test_doctor_reports_selected_monitor_without_calling_it(self):
        for value, text in (("missing", "missing (not found)"), ("herdr", "herdr (bundled)")):
            with (
                contextlib.redirect_stdout(io.StringIO()) as out,
                patch.object(adapter.Adapter, "call", side_effect=AssertionError("called")),
            ):
                rc = doctor.main(self.cfg(value))
            self.assertIn(f"worker monitor: {text}", out.getvalue())
            self.assertEqual(rc, int(value == "missing"))

    def test_named_herdr_override_is_an_executable(self):
        path = self.root / ".ravdo-plugins/ravdo-monitor-herdr"
        path.parent.mkdir()
        path.write_text("#!/bin/sh\nexit 1\n")
        path.chmod(0o755)
        selected = monitor.resolve(self.cfg("herdr"))
        self.assertEqual(selected.path, path)
        self.assertFalse(selected.in_process)

    def test_status_validation_rejects_invalid_results_and_accepts_unknown_fields(self):
        selected = monitor.Monitor(self.cfg("herdr"), "synthetic", self.root / "probe")
        selected._capabilities = {"protocol": 1, "name": "synthetic", "verbs": list(monitor.VERBS)}
        req = {"worker": "worker", "worktree": str(self.root)}
        for out in ({}, {"status": True}, {"status": "ready"}, {"status": "idle", "hint": 1}):
            with self.subTest(out=out), patch.object(selected, "exchange", return_value=(0, out)):
                with self.assertRaises(adapter.AdapterError):
                    selected.call("status", payload=req)
        with patch.object(selected, "exchange", return_value=(0, {"status": "idle", "future": 1})):
            self.assertEqual(selected.call("status", payload=req)["status"], "idle")

    def test_invalid_requests_fail_before_probing(self):
        selected = monitor.resolve(self.cfg("herdr"))
        for req in (
            {},
            {"worker": "", "worktree": str(self.root)},
            {"worker": "worker", "worktree": "relative"},
        ):
            with self.subTest(req=req), patch.object(monitor_herdr, "status") as probe:
                with self.assertRaises(adapter.AdapterError):
                    selected.call("status", payload=req)
                probe.assert_not_called()

    def test_herdr_probe_failures_are_visible_and_nonzero_still_means_gone(self):
        req = {"worker": "worker", "worktree": str(self.root)}
        for stdout in ("not JSON", "{}", '{"result": {"agent": {"agent_status": "ready"}}}'):
            with patch.object(
                monitor_herdr,
                "herdr",
                return_value=subprocess.CompletedProcess(["herdr"], 0, stdout, ""),
            ):
                rc, out = monitor_herdr.handle("status", [], req)
            self.assertEqual(rc, 1)
            self.assertIn("Herdr status probe failed", out["error"])
        with patch.object(
            monitor_herdr,
            "herdr",
            return_value=subprocess.CompletedProcess(["herdr"], 1, "", "no worker"),
        ):
            self.assertEqual(monitor_herdr.handle("status", [], req), (0, {"status": "gone"}))

    def test_failed_git_cleanliness_probe_cannot_report_ready(self):
        handoff = self.root / "handoff"
        handoff.write_text("HANDOFF COMPLETE\n")
        (self.root / "ravdo.toml").write_text("[policy]\nbase_branch = 'trunk'\n")
        selected = monitor.resolve(self.cfg("herdr"))
        good_count = subprocess.CompletedProcess(["git"], 0, "1", "")
        failed_status = subprocess.CompletedProcess(["git"], 1, "", "status unavailable")
        with (
            patch.object(worker_launch.monitor, "resolve", return_value=selected),
            patch.object(selected, "call", return_value={"status": "idle"}),
            patch.object(worker_common.subprocess, "run", side_effect=[good_count, failed_status]),
            patch.object(worker_launch.time, "sleep"),
            contextlib.redirect_stdout(io.StringIO()) as out,
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            cfg = config.Config(
                self.root, config.merge(self.data, {"policy": {"base_branch": "trunk"}})
            )
            rc = worker.main(cfg, ["watch", "worker", str(self.root), str(handoff)])
        self.assertEqual(rc, 1)
        self.assertNotIn("READY", out.getvalue())
        self.assertIn("git status failed", err.getvalue())

    @support.slow
    def test_the_bundled_monitor_passes_the_shared_suite(self):
        from ravdo import monitor_conformance

        results = monitor_conformance.run("herdr")
        self.assertEqual([r for r in results if not r[1]], [])
        self.assertGreaterEqual(len(results), 12)

    def test_the_headless_monitor_passes_the_shared_suite(self):
        from ravdo import monitor_conformance

        results = monitor_conformance.run("headless")
        self.assertEqual([r for r in results if not r[1]], [])
        skipped = [name for name, _, told in results if told.startswith("skipped")]
        self.assertEqual(
            skipped, ["blocked once per stretch", "idle and done share idle accounting"]
        )

    @support.slow
    def test_monitors_pass_shared_status_and_event_suite(self):
        from ravdo import monitor_conformance

        fixtures = Path(__file__).parent / "fixtures"
        for value in (
            str(fixtures / "ravdo-monitor-git"),
            str(fixtures / "ravdo-monitor-tmux"),
        ):
            with self.subTest(monitor=value):
                results = monitor_conformance.run(value)
                self.assertEqual([r for r in results if not r[1]], [])
                self.assertGreaterEqual(len(results), 12)

    @support.slow
    def test_suite_catches_a_monitor_that_claims_every_worker_is_idle(self):
        from ravdo import monitor_conformance

        path = self.root / "broken"
        path.write_text(
            (Path(__file__).parent / "fixtures/ravdo-monitor-git")
            .read_text()
            .replace('state = json.loads(state_path.read_text())["status"]', 'state = "idle"')
        )
        path.chmod(0o755)
        broken = {"normalized statuses", "working worker is not ready"}
        with support.only_check(*broken):
            results = monitor_conformance.run(str(path))
        self.assertEqual({name for name, ok, _ in results if not ok}, broken)


if __name__ == "__main__":
    unittest.main()
