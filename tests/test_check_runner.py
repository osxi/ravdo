"""One check-runner test set for the bundled runner (in process and as an executable) and a
synthetic BYO runner written without ravdo's code (ADR-0007)."""

import contextlib
import io
import unittest
from pathlib import Path

import support  # noqa: F401
from ravdo import check, check_conformance, check_runner, config, doctor
from support import slow
from test_check import project, run

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "ravdo-check-synthetic"
LOCK = check_conformance.LOCK
BARRIER = check_conformance.BARRIER


def runners() -> dict[str, str]:
    return {
        "bundled in process": "shell",
        "bundled executable": "tools/bundled",
        "synthetic BYO": "tools/runner",
    }


def make(spec: str, commands: str, extra: str = "") -> config.Config:
    cfg = project(f'[check]\nrunner = "{spec}"\n{extra}\n[commands]\n{commands}')
    (cfg.root / "tools").mkdir()
    (cfg.root / "tools/runner").symlink_to(FIXTURE)
    (cfg.root / "tools/bundled").symlink_to(check_runner.EXECUTABLE)
    return cfg


class EveryRunner(unittest.TestCase):
    def each(self, commands: str, extra: str = ""):
        for label, spec in runners().items():
            with self.subTest(runner=label):
                yield make(spec, commands, extra)

    def test_a_quick_gate_failure_never_starts_the_runner(self):
        for cfg in self.each('lint = "touch ran"\ntest = "touch ran"\n'):
            (cfg.root / "docs/records/adr/0001-x.md").write_text("no frontmatter\n")
            rc, out = run(cfg)
            self.assertEqual(rc, 1)
            self.assertIn("FAILED: records", out)
            self.assertFalse((cfg.root / "ran").exists())

    def test_full_runs_test_full_and_fast_runs_test(self):
        cmds = 'lint = "true"\ntest = "echo fast > mode"\ntest_full = "echo full > mode"\n'
        for cfg in self.each(cmds):
            self.assertEqual(run(cfg)[0], 0)
            self.assertEqual((cfg.root / "mode").read_text().strip(), "fast")
            self.assertEqual(run(cfg, full=True)[0], 0)
            self.assertEqual((cfg.root / "mode").read_text().strip(), "full")

    def test_a_failed_job_prints_its_log_and_the_others_finish(self):
        cmds = 'lint = "true"\ntest = "echo boom-output; exit 3"\n'
        for cfg in self.each(cmds, '[check.extra]\nother = "sleep 0.2; echo fine > done"'):
            rc, out = run(cfg)
            self.assertEqual(rc, 1)
            self.assertIn("boom-output", out)
            self.assertIn("FAILED: test", out)
            self.assertNotIn("All checks passed.", out)
            self.assertIn("fine", (cfg.root / "done").read_text())
            self.assertIn("boom-output", (cfg.root / "reports/check/test.log").read_text())
            found = (cfg.root / "reports/check/result.json").read_text()
            self.assertIn('"failed": ["test"]', found)

    def test_a_failed_lint_never_hands_test_to_the_runner(self):
        for cfg in self.each('lint = "exit 3"\ntest = "touch ran"\n'):
            rc, out = run(cfg)
            self.assertEqual(rc, 1)
            self.assertIn("FAILED: lint", out)
            self.assertFalse((cfg.root / "ran").exists())

    @slow
    def test_jobs_caps_how_many_run_at_once(self):
        for cfg in self.each(
            f'lint = "{LOCK}"\ntest = "{LOCK}"\n', f'[check.extra]\nthird = "{LOCK}"'
        ):
            rc, out = run(cfg, jobs=1)
            self.assertEqual(rc, 0, out)
            self.assertEqual(out.count("ok      "), 3)

    def test_without_a_cap_every_job_runs_at_once(self):
        for cfg in self.each(
            f'lint = "true"\ntest = "{BARRIER}"\n',
            f'[check.extra]\nsecond = "{BARRIER}"\nthird = "{BARRIER}"',
        ):
            rc, out = run(cfg)
            self.assertEqual(rc, 0, out)

    @slow
    def test_a_job_past_the_timeout_is_killed_with_its_children(self):
        sleeper = "sleep 600 & echo $! > child.pid; wait"
        for cfg in self.each(f'lint = "{sleeper}"\ntest = "true"\n'):
            rc, out = run(cfg, timeout=1)
            self.assertEqual(rc, 1)
            self.assertIn("FAILED: lint", out)
            self.assertIn("timed out", (cfg.root / "reports/check/lint.log").read_text())
            self.assertFalse(check_conformance.alive(int((cfg.root / "child.pid").read_text())))

    @slow
    def test_the_timeout_counts_from_the_job_start(self):
        for cfg in self.each('lint = "sleep 0.7"\ntest = "sleep 0.7"\n'):
            rc, out = run(cfg, timeout=1, jobs=1)
            self.assertEqual(rc, 0, out)

    def test_telemetry_timing_is_recorded_per_job(self):
        for cfg in self.each('lint = "true"\ntest = "true"\n'):
            self.assertEqual(run(cfg)[0], 0)
            self.assertTrue(list((cfg.root / "telemetry").glob("*.jsonl")))


class SelectionTest(unittest.TestCase):
    def test_a_missing_runner_is_an_error_not_a_fallback(self):
        cfg = make("nope", 'lint = "touch ran"\ntest = "touch ran"\n')
        rc, out = run(cfg)
        self.assertEqual(rc, 1)
        self.assertIn("FAILED: check runner", out)
        self.assertIn("no ravdo-check-nope", out)
        self.assertFalse((cfg.root / "ran").exists())

    def test_a_named_runner_resolves_from_the_plugin_directory(self):
        cfg = make("synthetic", 'lint = "true"\ntest = "true"\n')
        (cfg.root / ".ravdo-plugins").mkdir()
        (cfg.root / ".ravdo-plugins/ravdo-check-synthetic").symlink_to(FIXTURE)
        self.assertEqual(run(cfg)[0], 0)

    def test_a_runner_that_drops_a_job_fails_the_check(self):
        dropper = FIXTURE.read_text().replace(
            'jobs = [done[s["name"]] for s in req["specs"]]', "jobs = []"
        )
        cfg = make("tools/dropper", 'lint = "true"\ntest = "true"\n')
        (cfg.root / "tools/dropper").write_text(dropper)
        (cfg.root / "tools/dropper").chmod(0o755)
        rc, out = run(cfg)
        self.assertEqual(rc, 1)
        self.assertIn("no valid result for job 'lint'", out)

    def test_the_call_timeout_covers_every_wave_of_jobs(self):
        self.assertEqual(check.call_timeout(3, 900, None), 960)
        self.assertEqual(check.call_timeout(3, 900, 1), 3 * 900 + 60)
        self.assertEqual(check.call_timeout(0, 10, 4), 70)


@slow
class ConformanceTest(unittest.TestCase):
    def cfg(self) -> config.Config:
        return config.Config(support.mkdtemp().resolve(), config.DEFAULTS)

    def test_the_bundled_runner_passes_through_its_executable(self):
        for spec in ("shell", str(check_runner.EXECUTABLE)):
            with self.subTest(spec=spec):
                results = check_conformance.run(spec, self.cfg())
                self.assertEqual([r for r in results if not r[1]], [])
                self.assertGreaterEqual(len(results), 9)

    def test_a_synthetic_byo_runner_passes_the_same_suite(self):
        results = check_conformance.run(str(FIXTURE), self.cfg())
        self.assertEqual([r for r in results if not r[1]], [])

    def test_a_runner_that_ignores_the_cap_fails_it(self):
        broken = support.mkdtemp() / "ravdo-check-nocap"
        broken.write_text(
            FIXTURE.read_text().replace('req.get("jobs") or len(req["specs"]) or 1', "99")
        )
        broken.chmod(0o755)
        names = {n for n, ok, _ in check_conformance.run(str(broken), self.cfg()) if not ok}
        self.assertEqual(names, {"job cap"})

    def test_the_command_reports_and_exits_nonzero_on_a_missing_runner(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(check_conformance.main(self.cfg(), []), 0)
        self.assertRegex(out.getvalue(), r"conformance: (\d+) of \1 passed")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(check_conformance.main(self.cfg(), ["nope"]), 1)


class DoctorTest(unittest.TestCase):
    def report(self, extra: dict) -> tuple[int, str]:
        root = support.mkdtemp().resolve()
        (root / ".ravdo").mkdir()
        data = config.merge(config.DEFAULTS, {"project": {"name": "synthetic"}, **extra})
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rc = doctor.main(config.Config(root, data))
        return rc, out.getvalue()

    def test_reports_the_effective_runner(self):
        self.assertIn("check runner: bundled shell (in process)", self.report({})[1])
        rc, out = self.report({"check": {"runner": str(FIXTURE)}})
        self.assertIn(f"check runner: {FIXTURE} ({FIXTURE})", out)
        self.assertIn(f"check runner {FIXTURE}", out)

    def test_a_missing_runner_is_a_problem(self):
        rc, out = self.report({"check": {"runner": "nope"}})
        self.assertEqual(rc, 1)
        self.assertIn("MISSING check adapter 'nope': no ravdo-check-nope", out)


class CancelKillsJobs(unittest.TestCase):
    @slow
    def test_ctrl_c_kills_jobs_including_ones_that_start_their_own_session(self):
        import time
        from unittest import mock

        cfg = project('[commands]\nlint = "true"\ntest = "true"\n')
        script = "setsid sleep 600 & echo $! > child.pid; sleep 600 & echo $! > plain.pid; wait"
        job = check_runner.Job(cfg.root, "lint", script, "reports/check/lint.log")
        calls = {"n": 0}
        real_sleep = time.sleep

        def interrupt(secs):
            calls["n"] += 1
            if calls["n"] > 15 and (cfg.root / "plain.pid").exists():
                raise KeyboardInterrupt
            real_sleep(secs)

        with mock.patch.object(check_runner.time, "sleep", interrupt):
            with self.assertRaises(KeyboardInterrupt):
                check_runner.wait_jobs([job], 60)
        for name in ("child.pid", "plain.pid"):
            self.assertTrue(gone(int((cfg.root / name).read_text())), name)


def gone(pid: int, wait: float = 10.0) -> bool:
    """True once `pid` has exited: no /proc entry, or a zombie its new parent has not reaped yet
    (under load the reaper can lag the SIGKILL)."""
    import time

    deadline = time.monotonic() + wait
    while True:
        try:
            state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
        except (OSError, IndexError):
            return True
        if state in ("Z", "X") or not check_conformance.alive(pid):
            return True
        if time.monotonic() > deadline:
            return False
        time.sleep(0.1)


if __name__ == "__main__":
    unittest.main()
