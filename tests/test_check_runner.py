"""One check-runner test set for the bundled runner (in process and as an executable) and a
synthetic BYO runner written without ravdo's code (ADR-0007)."""

import contextlib
import io
import os
import shlex
import signal
import subprocess
import sys
import threading
import time
import unittest
from collections.abc import Callable
from pathlib import Path
from unittest import mock

import support  # noqa: F401
from ravdo import check, check_conformance, check_runner, config, doctor
from support import slow
from test_check import project, run

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "ravdo-check-synthetic"
LOCK = check_conformance.LOCK
BARRIER = check_conformance.BARRIER
SOONER_THAN_ANY_FULL_WAIT = 30
# A child that leaves the job's process group (no `setsid` binary: macOS has none) and only then
# writes its pid, so a test that waits for the file cannot pass on the group kill alone.
OWN_SESSION = (
    "import os, pathlib, time; os.setsid(); pathlib.Path('tmp').write_text(str(os.getpid())); "
    "os.replace('tmp', 'child.pid'); time.sleep(600)"
)


def no_proc():
    """Force the path of a system without /proc (macOS)."""
    return mock.patch.object(check_runner, "PROC", Path("/nonexistent/proc"))


def both_ways():
    return (("/proc", contextlib.nullcontext()), ("no /proc", no_proc()))


def no_exit_handles():
    """Force the path of a system without pidfd (macOS, an old kernel)."""
    refused = OSError("no pidfd")
    return mock.patch.object(check_runner.os, "pidfd_open", side_effect=refused, create=True)


def both_waits():
    return (("exit handles", contextlib.nullcontext()), ("no exit handles", no_exit_handles()))


def only_an_event_ends_a_wait():
    """Make a full wait so long that a test tells it from one that a job's end or limit ended."""
    return mock.patch.object(check_runner, "LONGEST_WAIT", 2 * SOONER_THAN_ANY_FULL_WAIT)


class Clock:
    """The runner's `time`: the real one, but a test can move it on and sees each sleep."""

    PAST_ANY_LIMIT = 1000

    def __init__(self, on_sleep: Callable[[], None] = lambda: None):
        self.on_sleep, self.moved, self.sleeps = on_sleep, 0, []

    def monotonic(self) -> float:
        return time.monotonic() + self.moved

    def sleep(self, secs: float) -> None:
        self.sleeps.append(secs)
        self.on_sleep()
        time.sleep(min(secs, 0.01))

    def move_past_any_limit(self) -> None:
        self.moved += self.PAST_ANY_LIMIT

    def used_by_the_runner(self):
        return mock.patch.object(check_runner, "time", self)


def kill_left(pid_file: Path) -> None:
    """Cleanup for a failing test: kill the one process that wrote its pid there, if it is still
    alive."""
    pid = int(pid_file.read_text().strip() or 0) if pid_file.is_file() else 0
    if pid and check_conformance.alive(pid):
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)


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
            f'lint = "true"\ntest = "{LOCK}"\n', f'[check.extra]\nthird = "{LOCK}"'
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
            self.assertTrue(gone(int((cfg.root / "child.pid").read_text())))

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
        # The suite turns this name into the path of check_runner.EXECUTABLE.
        results = check_conformance.run("shell", self.cfg())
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
        with support.only_check("job cap"):
            names = {n for n, ok, _ in check_conformance.run(str(broken), self.cfg()) if not ok}
        self.assertEqual(names, {"job cap"})

    def test_a_runner_that_adds_a_last_line_to_the_log_fails_it(self):
        # `check` reads that line to tell a job that did nothing from a pass (RV-378).
        broken = support.mkdtemp() / "ravdo-check-footer"
        broken.write_text(
            FIXTURE.read_text().replace("out.close()", 'out.write("job ended\\n"); out.close()')
        )
        broken.chmod(0o755)
        with support.only_check("jobs pass and log"):
            names = {n for n, ok, _ in check_conformance.run(str(broken), self.cfg()) if not ok}
        self.assertIn("jobs pass and log", names)

    def test_without_proc_a_runner_that_leaves_the_child_alive_fails_it(self):
        tmp = support.mkdtemp()
        broken, group = tmp / "ravdo-check-leaky", tmp / "group"
        kill_shell_only = f"open({str(group)!r}, 'w').write(str(proc.pid)); proc.kill()"
        broken.write_text(FIXTURE.read_text().replace("os.killpg(proc.pid, 9)", kill_shell_only))
        broken.chmod(0o755)
        # The sleeper the broken runner leaves behind, in the group of the one job it timed out.
        self.addCleanup(lambda: os.killpg(int(group.read_text()), signal.SIGKILL))
        killed_child = "timeout kills the job's children"
        short_wait_for_a_child_that_stays = mock.patch.object(
            check_conformance, "CHILD_EXIT_LIMIT", 0.5
        )
        with no_proc(), short_wait_for_a_child_that_stays, support.only_check(killed_child):
            names = {n for n, ok, _ in check_conformance.run(str(broken), self.cfg()) if not ok}
        self.assertEqual(names, {killed_child})

    def test_the_command_reports_and_exits_nonzero_on_a_missing_runner(self):
        one_check = support.only_check("jobs pass and log")
        with contextlib.redirect_stdout(io.StringIO()) as out, one_check:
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


class StoppedJobs(unittest.TestCase):
    """A canceled or timed-out job takes its whole tree, a child in its own session included."""

    def stop(self, cancel: bool):
        cfg = project('[commands]\nlint = "true"\ntest = "true"\n')
        own = f"{shlex.quote(sys.executable)} -c {shlex.quote(OWN_SESSION)}"
        script = f"{own} & sleep 600 & echo $! > plain.pid; wait"
        job = check_runner.Job(cfg.root, "lint", script, "reports/check/lint.log")
        files = [cfg.root / "child.pid", cfg.root / "plain.pid"]
        for file in files:
            self.addCleanup(kill_left, file)
        clock = Clock()

        def stop_when_the_tree_is_up(*_):
            self.assertEqual(clock.moved, 0, "the runner still waits for a job past its limit")
            if not all(f.is_file() and f.read_text().strip() for f in files):
                time.sleep(0.01)
            elif cancel:
                raise KeyboardInterrupt
            else:
                clock.move_past_any_limit()

        wait = mock.patch.object(check_runner, "wait_for_an_end", stop_when_the_tree_is_up)
        with clock.used_by_the_runner(), wait:
            if cancel:
                with self.assertRaises(KeyboardInterrupt):
                    check_runner.wait_jobs([job], 60)
            else:
                self.assertEqual(check_runner.wait_jobs([job], 60), [job])
                self.assertIn("timed out", job.log.read_text())
        return {f.name: int(f.read_text()) for f in files}

    @slow
    def test_the_whole_tree_dies_on_cancel_and_on_timeout(self):
        for cancel in (True, False):
            for label, ways in both_ways():
                with self.subTest(cancel=cancel, list_from=label):
                    with ways:
                        pids = self.stop(cancel)
                    for name, pid in pids.items():
                        self.assertTrue(gone(pid), name)

    def sleeper(self) -> subprocess.Popen:
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        return proc

    def test_alive_tells_a_live_process_from_an_exited_one(self):
        for label, ways in both_ways():
            with self.subTest(list_from=label), ways:
                child = self.sleeper()
                self.assertTrue(check_conformance.alive(child.pid))
                child.kill()
                self.assertTrue(gone(child.pid))  # not reaped yet: a zombie
                child.wait()
                self.assertFalse(check_conformance.alive(child.pid))

    def test_a_pid_that_changed_hands_after_the_snapshot_is_not_signaled(self):
        cfg = project('[commands]\nlint = "true"\ntest = "true"\n')
        job = check_runner.Job(cfg.root, "lint", "sleep 600", "reports/check/lint.log")
        other = self.sleeper()
        job.start()
        self.addCleanup(job.close)
        with mock.patch.object(check_runner, "descendants", lambda _: {other.pid: "earlier"}):
            job.kill()
        with self.assertRaises(subprocess.TimeoutExpired):
            other.wait(timeout=0.5)

    def test_with_no_process_list_a_job_is_still_killed_and_no_pid_is_called_dead(self):
        cfg = project('[commands]\nlint = "true"\ntest = "true"\n')
        job = check_runner.Job(cfg.root, "lint", "sleep 600", "reports/check/lint.log")
        job.start()
        self.addCleanup(job.close)
        no_ps = mock.patch.object(check_runner.subprocess, "run", side_effect=OSError("no ps"))
        with no_proc(), no_ps:
            job.kill()
            self.assertTrue(check_conformance.alive(job.proc.pid), "cannot tell, so not dead")
        self.assertIsNotNone(job.proc.returncode)


class WaitingForJobs(unittest.TestCase):
    """How the bundled runner learns that a job ended or that its time is up."""

    def setUp(self):
        self.root = support.mkdtemp()

    def job(self, name: str, cmd: str) -> check_runner.Job:
        return check_runner.Job(self.root, name, cmd, f"{name}.log")

    def test_an_exit_handle_ends_the_wait_without_repeated_looks(self):
        handle = check_runner.exit_handle(os.getpid())
        if handle is None:
            self.skipTest("no pidfd on this system")
        os.close(handle)
        clock, job = Clock(), self.job("a", "sleep 0.5")
        waits = mock.Mock(wraps=check_runner.wait_for_an_end)
        spied = mock.patch.object(check_runner, "wait_for_an_end", waits)
        with clock.used_by_the_runner(), spied, only_an_event_ends_a_wait():
            self.assertEqual(check_runner.wait_jobs([job], 600), [])
        self.assertLess(job.secs, SOONER_THAN_ANY_FULL_WAIT)
        self.assertEqual(clock.sleeps, [])
        self.assertLessEqual(waits.call_count, 2)

    def test_without_exit_handles_pauses_grow_to_a_tenth_and_start_again_with_each_job(self):
        pauses = {"a": [], "b": []}

        def end_the_job_after_twelve_pauses():
            name = "b" if (self.root / "b.log").exists() else "a"
            pauses[name].append(clock.sleeps[-1])
            if len(pauses[name]) == 12:
                (self.root / f"go-{name}").touch()

        clock = Clock(end_the_job_after_twelve_pauses)
        jobs = [self.job(n, f"until [ -e go-{n} ]; do sleep 0.01; done") for n in pauses]
        with clock.used_by_the_runner(), no_exit_handles():
            self.assertEqual(check_runner.wait_jobs(jobs, 60, limit=1), [])
        for name, seen in pauses.items():
            with self.subTest(job=name):
                self.assertLessEqual(seen[0], 0.005)
                self.assertEqual(seen, sorted(seen))
                self.assertEqual(set(seen[9:]), {0.1})

    def test_nothing_sleeps_after_the_last_job_ended(self):
        for label, ways in both_waits():
            clock, sleeps_so_far = Clock(), []

            def note_the_end(_, clock=clock, sleeps_so_far=sleeps_so_far):
                sleeps_so_far.append(len(clock.sleeps))

            with self.subTest(wait=label), ways, clock.used_by_the_runner():
                check_runner.wait_jobs([self.job("a", "true")], 60, done=note_the_end)
                self.assertEqual(sleeps_so_far, [len(clock.sleeps)])

    def test_a_job_past_its_limit_ends_the_wait(self):
        for label, ways in both_waits():
            with self.subTest(wait=label), ways, only_an_event_ends_a_wait():
                job = self.job("a", "sleep 600")
                self.assertEqual(check_runner.wait_jobs([job], 0.2), [job])
                self.assertLess(job.secs, SOONER_THAN_ANY_FULL_WAIT)
                self.assertEqual(job.rc, -1)
                self.assertIn("timed out after 0.2s", job.log.read_text())

    def test_a_limit_of_years_is_accepted(self):
        for label, ways in both_waits():
            with self.subTest(wait=label), ways:
                job = self.job("a", "sleep 0.1")
                self.assertEqual(check_runner.wait_jobs([job], 10**9), [])

    def test_the_limit_counts_from_the_start_of_each_job_not_of_the_run(self):
        clock = Clock()
        jobs = [self.job("a", "true"), self.job("b", "sleep 0.3")]
        with clock.used_by_the_runner():
            failed = check_runner.wait_jobs(
                jobs, 60, limit=1, done=lambda _: clock.move_past_any_limit()
            )
        self.assertEqual(failed, [])

    def test_ctrl_c_ends_the_wait_and_kills_the_job(self):
        self.addCleanup(signal.signal, signal.SIGINT, signal.getsignal(signal.SIGINT))
        signal.signal(signal.SIGINT, signal.default_int_handler)
        real_wait = check_runner.wait_for_an_end
        for label, ways in both_waits():
            with self.subTest(wait=label), ways:
                waiting = threading.Event()

                def wait(*args, waiting=waiting):
                    waiting.set()
                    real_wait(*args)

                def press_ctrl_c(waiting=waiting):
                    if waiting.wait(30):
                        signal.pthread_kill(threading.main_thread().ident, signal.SIGINT)

                job, presser = self.job("a", "sleep 600"), threading.Thread(target=press_ctrl_c)
                with mock.patch.object(check_runner, "wait_for_an_end", wait):
                    presser.start()
                    with self.assertRaises(KeyboardInterrupt):
                        check_runner.wait_jobs([job], 60)
                presser.join()
                self.assertEqual(job.proc.returncode, -signal.SIGKILL)

    def test_a_finished_run_leaves_no_file_open(self):
        for cmd, limit in (("true", 60), ("sleep 600", 0.1)):
            with self.subTest(cmd=cmd):
                before = len(os.listdir("/dev/fd"))
                check_runner.wait_jobs([self.job("a", cmd)], limit)
                self.assertEqual(len(os.listdir("/dev/fd")), before)


def gone(pid: int, wait: float = 10.0) -> bool:
    """True once `pid` is no longer alive (under load the reaper can lag the SIGKILL)."""
    deadline = time.monotonic() + wait
    while check_conformance.alive(pid):
        if time.monotonic() > deadline:
            return False
        time.sleep(0.1)
    return True


if __name__ == "__main__":
    unittest.main()
