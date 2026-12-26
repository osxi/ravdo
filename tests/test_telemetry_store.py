"""Telemetry selection and its reusable load/append contract."""

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import adapter, check, config, doctor, telemetry
from ravdo.telemetry import store
from test_telemetry import SECRET, claude_session, codex_session, git, make_project, run

FIXTURE = support.REPO / "tests/fixtures/ravdo-telemetry-synthetic"


class TelemetryStoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.cfg = config.Config(self.root, config.DEFAULTS)

    def select(self, value):
        self.cfg = config.Config(
            self.root, config.merge(config.DEFAULTS, {"telemetry": {"store": value}})
        )
        return store.resolve(self.cfg)

    def test_bundled_and_byo_pass_the_same_profile_suite(self):
        from ravdo import adapter_conformance
        from ravdo.telemetry import conformance

        for spec in ("jsonl", str(FIXTURE)):
            with self.subTest(store=spec):
                results = conformance.run(spec)
                self.assertGreaterEqual(len(results), 9)
                self.assertEqual([r for r in results if not r[1]], [], results)
        suite = adapter_conformance.Suite(store.resolve(self.cfg))
        conformance.checks(suite)
        self.assertEqual([r for r in suite.results if not r[1]], [], suite.results)

    def test_named_selection_and_default_shadowing(self):
        folder = self.root / ".ravdo-plugins"
        folder.mkdir()
        for name in ("synthetic", "jsonl"):
            shutil.copy2(FIXTURE, folder / f"ravdo-telemetry-{name}")
            selected = self.select(name)
            self.assertEqual(selected.path, folder / f"ravdo-telemetry-{name}")
            self.assertFalse(selected.in_process)
            self.assertEqual(selected.load(store.ATTEMPTS), {})

    def test_missing_or_invalid_selection_never_falls_back(self):
        for value in ("missing-synthetic", False, "", 42):
            with self.subTest(value=value):
                with self.assertRaisesRegex(adapter.AdapterError, "telemetry"):
                    self.select(value)
                self.assertFalse((self.root / "telemetry").exists())

    def test_bundled_optimization_matches_the_executable(self):
        selected = store.resolve(self.cfg)
        executable = store.AdapterStore(self.cfg, selected.name, selected.path)
        self.assertTrue(selected.in_process)
        self.assertEqual(selected.call("capabilities"), executable.call("capabilities"))
        rec = {"id": "synthetic", "seconds": 2}
        self.assertTrue(selected.append(store.TIMINGS, rec))
        self.assertFalse(executable.append(store.TIMINGS, rec))
        changed = {**rec, "seconds": 3}
        self.assertTrue(executable.append(store.TIMINGS, changed))
        self.assertEqual(selected.load(store.TIMINGS), executable.load(store.TIMINGS))
        db = store.Store(self.root)
        with db.path(store.TIMINGS).open("a") as stream:
            stream.write('broken\n[]\n{"id":"synthetic","seconds":4}\n')
        self.assertEqual(selected.load(store.TIMINGS)["synthetic"]["seconds"], 4)

    def test_invalid_outputs_and_protocol_are_actionable_errors(self):
        selected = store.resolve(self.cfg)
        selected.negotiate = False
        for response in (
            {},
            {"records": []},
            {"records": {"x": None}},
            {"records": {"x": {"id": "y"}}},
        ):
            with (
                self.subTest(response=response),
                patch.object(selected, "exchange", return_value=(0, response)),
            ):
                with self.assertRaisesRegex(adapter.AdapterError, "telemetry.*load"):
                    selected.load(store.TIMINGS)
        with patch.object(selected, "exchange", return_value=(0, {"written": 1})):
            with self.assertRaisesRegex(adapter.AdapterError, "telemetry.*append"):
                selected.append(store.TIMINGS, {"id": "synthetic"})
        with patch.object(selected, "exchange", return_value=(0, {"protocol": 999})):
            with self.assertRaisesRegex(adapter.AdapterError, "protocol 999"):
                selected.capabilities()

    def test_doctor_resolves_without_calling_and_flags_missing_store(self):
        self.select(str(FIXTURE))
        out = io.StringIO()
        with (
            contextlib.redirect_stdout(out),
            patch.object(
                store.AdapterStore, "exchange", side_effect=AssertionError("must not invoke")
            ),
        ):
            doctor.main(self.cfg)
        self.assertIn(f"telemetry store {FIXTURE}", out.getvalue())
        self.cfg = config.Config(
            self.root, config.merge(config.DEFAULTS, {"telemetry": {"store": "missing-synthetic"}})
        )
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(doctor.main(self.cfg), 1)
        self.assertIn("MISSING telemetry", out.getvalue())

    def test_timing_store_failures_preserve_command_result(self):
        for value in ("missing-synthetic", str(self.root / "missing-store")):
            self.cfg = config.Config(
                self.root, config.merge(config.DEFAULTS, {"telemetry": {"store": value}})
            )
            self.assertEqual(telemetry.timed(self.cfg, "synthetic", False, lambda: 7), 7)
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                self.assertEqual(telemetry.main(["report", "--json"], self.cfg), 1)
            self.assertIn("telemetry", err.getvalue())
        self.assertFalse((self.root / "telemetry").exists())
        self.cfg = config.Config(self.root, config.DEFAULTS)
        with patch.object(store.AdapterStore, "append", side_effect=OSError("synthetic failure")):
            self.assertEqual(telemetry.timed(self.cfg, "synthetic", False, lambda: 0), 0)

    def test_timing_timeout_and_malformed_store_output_are_nonfatal(self):
        for mode in ("hang", "nojson", "signal", "coded"):
            path = self.root / f"adapter-{mode}"
            path.symlink_to(support.REPO / "tests/fixtures/ravdo-adapter-fixture")
            selected = self.select(str(path))
            selected.negotiate = False
            selected.timeout = 0.1
            with patch.object(store, "resolve", return_value=selected):
                self.assertEqual(telemetry.timed(self.cfg, "synthetic", False, lambda: 7), 7)
        self.assertFalse((self.root / "telemetry").exists())

    @support.slow
    def test_harvest_outcomes_reports_and_command_timings_use_selected_store(self):
        cfg = make_project()
        self.addCleanup(shutil.rmtree, cfg.root)
        with (cfg.root / "ravdo.toml").open("a") as stream:
            stream.write(f"\n[telemetry]\nstore = {json.dumps(str(FIXTURE))}\n")
        cfg = config.load(cfg.root)
        claude, codex = self.root / "claude", self.root / "codex"
        claude_session(claude, "synthetic-a", str(cfg.root), "feat/ab-7-thing")
        codex_session(codex, "synthetic-b", str(cfg.root), "feat/ab-7-thing")
        git(cfg.root, "commit", "-q", "--allow-empty", "-m", "Merge feat/ab-7-thing (AB-7)")
        for expected in (2, 0):
            rc, out, _ = run(cfg, ["harvest", "--all"], claude=claude, codex=codex)
            self.assertEqual(rc, 0)
            self.assertIn(f"wrote {expected} record(s)", out)
        self.assertEqual(run(cfg, ["outcome", "AB-7", "accepted", "false"])[0], 0)
        self.assertEqual(run(cfg, ["outcome", "AB-7", "corrections", "2"])[0], 0)
        run(cfg, ["harvest", "--all"], claude=claude, codex=codex)
        with (
            contextlib.redirect_stdout(io.StringIO()),
            patch.object(check, "quick_steps", return_value=[]),
        ):
            self.assertEqual(check.run(cfg, jobs=1), 0)
            self.assertEqual(check.passthrough(cfg, "test", []), 0)
        rc, out, _ = run(cfg, ["report", "--role", "all", "--json"])
        self.assertEqual(rc, 0)
        data = json.loads(out)
        self.assertEqual(data["category"][0]["attempts"], 2)
        self.assertEqual(data["category"][0]["accepted"], "0/2")
        self.assertEqual(data["category"][0]["avg_corrections"], 2)
        self.assertEqual(sum(r["count"] for r in data["timing"]), 3)
        self.assertFalse((cfg.root / "telemetry").exists())
        saved = (cfg.root / "synthetic-telemetry.json").read_text()
        for forbidden in (SECRET, str(cfg.root), "acct-1234", "acct-9", "/secret/path"):
            self.assertNotIn(forbidden, saved)


if __name__ == "__main__":
    unittest.main()
