"""Selectable notifier: watch events are routed once each; delivery never changes readiness."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import (
    adapter,
    config,
    doctor,
    notifier,
    notifier_stdout,
    worker,
    worker_common,
    worker_launch,
)

FIXTURE = support.REPO / "tests/fixtures/ravdo-notifier-synthetic"


class FakeMonitor:
    def __init__(self, statuses):
        self.statuses = iter(statuses)

    def call(self, verb, payload=None):
        return {"status": next(self.statuses, "gone")}


class FakeNotifier:
    name = "fake"

    def __init__(self, fail=None):
        self.sent, self.fail = [], fail

    def call(self, verb, payload=None):
        self.sent.append(payload)
        if isinstance(self.fail, Exception):
            raise self.fail
        return {"delivered": self.fail is None}


class NotifierTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        (self.root / ".ravdo").mkdir()
        self.data = config.merge(config.DEFAULTS, {"project": {"name": "synthetic"}})
        self.handoff = self.root / "handoff"

    def cfg(self, value=None):
        extra = {"worker": {"notifier": value}} if value else {}
        return config.Config(self.root, config.merge(self.data, extra))

    def watch(self, statuses, sink, *, text="HANDOFF COMPLETE\n", dirt=(), idle_polls=40):
        self.handoff.write_text(text)
        outputs = iter(["1"] * 100)

        def git_out(_wt, *args):
            return next(outputs) if args[0] == "rev-list" else "".join(f"{d}\n" for d in dirt)

        with (
            patch.object(worker_launch.monitor, "resolve", return_value=FakeMonitor(statuses)),
            patch.object(worker_launch.notifier, "resolve", return_value=sink),
            patch.object(worker_common, "git_out", side_effect=git_out),
            patch.object(worker_launch.time, "sleep"),
            contextlib.redirect_stdout(io.StringIO()) as out,
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            rc = worker_launch.watch(
                self.cfg(),
                "synthetic-worker",
                self.root,
                self.handoff,
                base="trunk",
                interval=0,
                idle_polls=idle_polls,
            )
        return rc, out.getvalue().splitlines(), err.getvalue()

    def test_each_event_is_routed_once_with_the_printed_summary(self):
        sink = FakeNotifier()
        rc, lines, _ = self.watch(["blocked", "blocked", "idle"], sink)
        self.assertEqual((rc, lines[-1]), (0, "READY: 1 commits"))
        self.assertEqual(
            [(s["event"], s["summary"]) for s in sink.sent],
            [("blocked", lines[0]), ("ready", "READY: 1 commits")],
        )
        self.assertTrue(all(s["worker"] == "synthetic-worker" for s in sink.sent))
        self.assertTrue(lines[0].startswith("BLOCKED: needs approval"))

    def test_blocked_dirty_idle_and_gone_events(self):
        sink = FakeNotifier()
        rc, lines, _ = self.watch(
            ["blocked", "blocked", "working", "blocked"], sink, text="", idle_polls=2
        )
        self.assertEqual(rc, 1)
        self.assertEqual([s["event"] for s in sink.sent], ["blocked", "blocked", "gone"])
        sink = FakeNotifier()
        rc, lines, _ = self.watch(["idle", "idle", "idle"], sink, dirt=["?? stray"])
        self.assertEqual([s["event"] for s in sink.sent], ["dirty", "gone"])
        self.assertEqual(sink.sent[0]["summary"], lines[0])
        self.assertEqual(len(lines), 2)
        sink = FakeNotifier()
        self.watch(["idle", "done", "idle", "done"], sink, text="", idle_polls=2)
        self.assertEqual([s["event"] for s in sink.sent], ["idle", "gone"])

    def test_delivery_failures_are_visible_and_change_nothing_else(self):
        base = self.watch(["idle"], FakeNotifier())
        for failure, text in (
            (adapter.AdapterError("sink down", "notifier", "notify"), "sink down"),
            (False, "not delivered"),
        ):
            with self.subTest(failure=failure):
                rc, lines, err = self.watch(["idle"], FakeNotifier(fail=failure))
                self.assertEqual((rc, lines), base[:2])
                self.assertIn(text, err)
        rc, lines, err = self.watch(["working"], FakeNotifier(fail=OSError("down")), text="")
        self.assertEqual((rc, lines), (1, ["agent gone"]))
        self.assertIn("down", err)

    def test_failed_notifier_cannot_make_an_incomplete_worker_ready(self):
        rc, lines, _ = self.watch(
            ["idle"], FakeNotifier(fail=adapter.AdapterError("x", "notifier")), text="notes\n"
        )
        self.assertEqual((rc, lines), (1, ["agent gone"]))

    def test_missing_selection_fails_before_sleep_without_fallback(self):
        with (
            patch.object(worker_launch.time, "sleep") as sleep,
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            rc = worker.main(self.cfg("missing"), ["watch", "worker", str(self.root), "handoff"])
        self.assertEqual(rc, 1)
        self.assertIn("no ravdo-notifier-missing", err.getvalue())
        sleep.assert_not_called()

    def test_default_is_bundled_stdout_with_no_external_destination(self):
        selected = notifier.resolve(self.cfg())
        self.assertEqual((selected.name, selected.in_process), ("stdout", True))
        payload = {"event": "ready", "worker": "w", "summary": "READY: 1 commits"}
        for run in (selected, notifier.Notifier(self.cfg(), "stdout", selected.path)):
            self.assertEqual(run.call("notify", payload=payload), {"delivered": True})
        self.assertEqual(notifier_stdout.handle("capabilities", [], {})[1]["name"], "stdout")

    def test_requests_are_validated_before_delivery(self):
        good = {"event": "gone", "worker": "w", "summary": "agent gone"}
        self.assertEqual(notifier.problems(good), "")
        self.assertEqual(notifier.problems({**good, "task": "RV-1"}), "")
        for bad in (
            {},
            {**good, "event": "started"},
            {**good, "worker": ""},
            {**good, "summary": 1},
            {**good, "task": 1},
        ):
            with self.subTest(bad=bad):
                self.assertTrue(notifier.problems(bad))
                rc, out = notifier_stdout.handle("notify", [], bad)
                self.assertEqual((rc, out["code"]), (1, "invalid-input"))
        rc, out = notifier_stdout.handle("other", [], {})
        self.assertEqual((rc, out["code"]), (1, "unsupported-verb"))

    def test_byo_notifier_receives_the_event_through_the_host_path(self):
        selected = notifier.resolve(self.cfg(str(FIXTURE)))
        payload = {"event": "blocked", "worker": "w", "summary": "BLOCKED: needs approval"}
        self.assertEqual(selected.call("notify", payload=payload), {"delivered": True})
        sink = self.root / "reports/notifications.jsonl"
        self.assertEqual(sink.read_text().splitlines(), [json.dumps(payload)])

    def test_result_validation_requires_a_boolean(self):
        selected = notifier.Notifier(self.cfg(), "synthetic", self.root / "sink")
        selected._capabilities = {"protocol": 1, "name": "x", "verbs": list(notifier.VERBS)}
        payload = {"event": "idle", "worker": "w", "summary": "IDLE"}
        for out in ({}, {"delivered": "yes"}):
            with patch.object(selected, "exchange", return_value=(0, out)):
                with self.assertRaises(adapter.AdapterError):
                    selected.call("notify", payload=payload)

    def test_doctor_reports_selected_notifier_without_calling_it(self):
        for value, text in (
            (None, "stdout (bundled)"),
            ("missing", "missing (not found)"),
            (str(FIXTURE), f"{FIXTURE} ({FIXTURE})"),
        ):
            with (
                contextlib.redirect_stdout(io.StringIO()) as out,
                patch.object(adapter.Adapter, "call", side_effect=AssertionError("called")),
            ):
                rc = doctor.main(self.cfg(value))
            self.assertIn(f"notifier: {text}", out.getvalue())
            self.assertEqual(rc, int(value == "missing"))

    @support.slow
    def test_the_bundled_notifier_passes_the_shared_suite(self):
        from ravdo import notifier_conformance

        results = notifier_conformance.run("stdout")
        self.assertEqual([r for r in results if not r[1]], [])
        self.assertGreaterEqual(len(results), 8)

    @support.slow
    def test_a_byo_notifier_passes_the_shared_suite(self):
        from ravdo import notifier_conformance

        results = notifier_conformance.run(str(FIXTURE))
        self.assertEqual([r for r in results if not r[1]], [])
        self.assertGreaterEqual(len(results), 8)

    @support.slow
    def test_suite_catches_a_notifier_that_claims_delivery_without_validating(self):
        from ravdo import notifier_conformance

        path = self.root / "broken"
        path.write_text(FIXTURE.read_text().replace('reply({"error": "event, worker', "pass  # ("))
        path.chmod(0o755)
        with support.only_check("invalid events change nothing"):
            results = notifier_conformance.run(str(path))
        self.assertEqual([ok for _name, ok, _detail in results], [False], results)


if __name__ == "__main__":
    unittest.main()
