"""The launcher profile and its internal worker caller use the shared transport."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import (
    adapter,
    config,
    doctor,
    launcher,
    launcher_herdr,
    plugins,
    worker_common,
    worker_launch,
    worker_sandbox,
)


class LauncherSelectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / ".ravdo").mkdir()
        self.data = config.merge(config.DEFAULTS, {"project": {"name": "synthetic"}})

    def cfg(self, value):
        return config.Config(self.root, config.merge(self.data, {"worker": {"launcher": value}}))

    def test_worker_calls_selected_launcher_with_contract_and_permissions(self):
        exe = self.root / "launcher"
        exe.write_text("""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
if sys.argv[1] == "capabilities":
    print(json.dumps({"protocol": 1, "name": "synthetic", "verbs": ["capabilities", "launch"]}))
else:
    req = json.load(sys.stdin)
    root = Path(os.environ["RAVDO_ROOT"])
    (root / "request.json").write_text(json.dumps(req))
    wt = root / "checkout"
    print(json.dumps({"worker": req["name"], "worktree": str(wt),
        "handoff": str(wt / req["handoff"]), "base": "trunk"}))
""")
        exe.chmod(0o755)
        with (
            patch.object(worker_common, "fetch_task", return_value={"title": "Synthetic slice"}),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            rc = worker_launch.launch(
                self.cfg("./launcher"), ["8", "slice", "codex", "sonnet", "high", "", ""]
            )
        self.assertEqual(rc, 0)
        req = json.loads((self.root / "request.json").read_text())
        self.assertIn("Synthetic slice", req["contract"])
        self.assertIn("{worktree}/reports/ab-8-handoff.md", req["contract"])
        self.assertIn('decision="forbidden"', req["permissions"][0]["content"])
        self.assertEqual(req["permissions"][0]["path"], ".codex/rules/worker.local.rules")
        self.assertIn("claim on trunk:", out.getvalue())

    def test_missing_selection_is_reported_without_launching_herdr(self):
        with (
            patch.object(worker_common, "fetch_task", return_value={"title": "Synthetic slice"}),
            patch.object(launcher_herdr, "herdr") as herdr,
            patch.object(worker_sandbox, "unavailable", return_value=None),  # as on any machine
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            rc = worker_launch.launch(
                self.cfg("missing"), ["8", "slice", "claude", "sonnet", "high", "", ""]
            )
        self.assertEqual(rc, 1)
        self.assertIn("no ravdo-launcher-missing", err.getvalue())
        herdr.assert_not_called()

    def test_doctor_reports_selection_and_missing_executable_without_calls(self):
        with (
            contextlib.redirect_stdout(io.StringIO()) as out,
            patch.object(
                adapter.Adapter, "call", side_effect=AssertionError("doctor called adapter")
            ),
        ):
            rc = doctor.main(self.cfg("missing"))
        self.assertEqual(rc, 1)
        self.assertIn("worker launcher: missing (not found)", out.getvalue())
        self.assertIn("no ravdo-launcher-missing", out.getvalue())


def bundled_herdr_without_settle(case) -> str:
    """The bundled herdr launcher script, run with no wait for an agent's startup rejection.

    The fake agent prints one at once, so the 5s per launch was idle time (RV-352).
    """
    tmp = tempfile.TemporaryDirectory()
    case.addCleanup(tmp.cleanup)
    path = Path(tmp.name) / "ravdo-launcher-herdr"
    path.write_text(f"""#!{sys.executable}
import runpy, sys
sys.path.insert(0, {str(support.REPO / "framework" / "lib")!r})
from ravdo import launcher_herdr
launcher_herdr.SETTLE_SECONDS = 0
runpy.run_path({str(plugins.BUNDLED / "ravdo-launcher-herdr")!r}, run_name="__main__")
""")
    path.chmod(0o755)
    return str(path)


class LauncherConformanceTest(unittest.TestCase):
    @support.slow
    def test_launchers_pass_the_same_suite(self):
        from ravdo import launcher_conformance

        fixtures = Path(__file__).parent / "fixtures"
        # The first spec stands in for the name "herdr", which must still find the bundled script.
        name_cfg = config.Config(fixtures, config.DEFAULTS)
        self.assertEqual(
            adapter.locate(name_cfg, "launcher", "herdr")[1],
            plugins.BUNDLED / "ravdo-launcher-herdr",
        )
        bundled = bundled_herdr_without_settle(self)
        for spec in (
            bundled,
            str(fixtures / "ravdo-launcher-git"),
            str(fixtures / "ravdo-launcher-tmux"),
        ):
            with self.subTest(launcher=spec):
                results = launcher_conformance.run(spec)
                self.assertEqual([r for r in results if not r[1]], [])
                self.assertGreaterEqual(len(results), 11)
                skipped = {n.split()[0] for n, _, told in results if told.startswith("skipped")}
                verbs = {"read", "answer", "send", "stop", "resume"}
                self.assertEqual(skipped, {bundled: set()}.get(spec, verbs))

    @support.slow
    def test_the_headless_launcher_passes_the_same_suite(self):
        from ravdo import launcher_conformance

        results = launcher_conformance.run("headless")
        self.assertEqual([r for r in results if not r[1]], [])
        skipped = [n for n, _, told in results if told.startswith("skipped")]
        self.assertEqual(skipped, ["answer presses the key"])  # it never waits for an answer

    @support.slow
    def test_suite_catches_optional_verbs_that_do_nothing(self):
        from ravdo import launcher_conformance

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken"
            path.write_text(f"""#!/usr/bin/env python3
import sys
sys.path.insert(0, {str(support.REPO / "framework/lib")!r})
from ravdo import launcher, launcher_herdr as herdr
herdr.SETTLE_SECONDS = 0
nothing = {{"read": {{"text": ""}}, "resume": {{"resumed": True}}}}
for verb, out in {{**nothing, "answer": {{"sent": True}}, "send": {{"sent": True}}}}.items():
    herdr.HANDLERS[verb] = lambda cfg, req, out=out: out
launcher.serve(herdr.handle)
""")
            path.chmod(0o755)
            broken = {
                "read shows a launched worker",
                "answer presses the key",
                "send delivers a correction",
                "resume delivers the contract after a failed start",
            }
            with support.only_check("claude worktree, permissions and contract", *broken):
                results = launcher_conformance.run(str(path))
        self.assertEqual({n for n, ok, _ in results if not ok}, broken)

    def test_suite_catches_a_launcher_that_ignores_prepare(self):
        from ravdo import launcher_conformance

        spec = Path(__file__).parent / "fixtures/ravdo-launcher-git"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken"
            path.write_text(spec.read_text().replace('req.get("prepare")', "None"))
            path.chmod(0o755)
            broken = {"prepare runs before the agent starts", "a failed prepare starts no agent"}
            with support.only_check(*broken):
                results = launcher_conformance.run(str(path))
        self.assertEqual({n for n, ok, _ in results if not ok}, broken)

    def test_suite_catches_a_launcher_that_drops_permissions(self):
        from ravdo import launcher_conformance

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken"
            fixture = Path(__file__).parent / "fixtures/ravdo-launcher-git"
            path.write_text(
                fixture.read_text().replace(
                    'target.write_text(item["content"])', 'target.write_text("dropped")'
                )
            )
            path.chmod(0o755)
            broken = {
                "claude worktree, permissions and contract",
                "codex worktree, permissions and contract",
            }
            with support.only_check(*broken):
                results = launcher_conformance.run(str(path))
        self.assertEqual({n for n, ok, _ in results if not ok}, broken)


class LauncherValidationTest(unittest.TestCase):
    def test_result_validation_and_unknown_fields(self):
        from ravdo.launcher_conformance import request

        cfg = config.Config(Path("/tmp"), config.DEFAULTS)
        selected = launcher.Launcher(cfg, "synthetic", Path("/tmp/launcher"))
        req = request("claude", "result")
        good = {
            "worker": req["name"],
            "worktree": "/tmp/checkout",
            "handoff": f"/tmp/checkout/{req['handoff']}",
            "base": "trunk",
        }
        selected._capabilities = {"protocol": 1, "name": "synthetic", "verbs": list(launcher.VERBS)}
        for change in (
            {"worker": "another-worker"},
            {"worktree": "relative"},
            {"handoff": "/tmp/wrong"},
            {"base": ""},
            {"base": 1},
            {"worktree": None},
        ):
            with (
                self.subTest(change=change),
                patch.object(selected, "exchange", return_value=(0, {**good, **change})),
            ):
                with self.assertRaises(adapter.AdapterError):
                    selected.call("launch", payload=req)
        with patch.object(selected, "exchange", return_value=(0, {**good, "future": True})):
            self.assertEqual(selected.call("launch", payload=req)["worktree"], good["worktree"])

    def test_named_herdr_override_uses_the_executable(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = config.merge(config.DEFAULTS, {"worker": {"launcher": "herdr"}})
            cfg = config.Config(Path(tmp), data)
            plugin = Path(tmp) / ".ravdo-plugins/ravdo-launcher-herdr"
            plugin.parent.mkdir()
            plugin.write_text("#!/bin/sh\nexit 1\n")
            plugin.chmod(0o755)
            selected = launcher.resolve(cfg)
            self.assertEqual(selected.path, plugin)
            self.assertFalse(selected.in_process)

    def test_herdr_timeout_cleans_its_child_group(self):
        import subprocess

        with (
            patch.object(launcher_herdr.subprocess, "Popen") as popen,
            patch.object(adapter, "_kill") as kill,
        ):
            popen.return_value.communicate.side_effect = subprocess.TimeoutExpired("herdr", 15)
            with self.assertRaisesRegex(RuntimeError, "timed out"):
                launcher_herdr.herdr("workspace", "list")
        kill.assert_called_once_with(popen.return_value)
