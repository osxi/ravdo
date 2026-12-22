"""RV-338: concurrent checks split the machine's CPUs; a share is a kernel lock on a file."""

import contextlib
import io
import os
import signal
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

import support
from ravdo import check_conformance, cpu_share
from test_check import project, run
from test_check_runner import gone, make, runners

RAVDO = support.REPO / "framework" / "ravdo"
SHOW = 'echo "[$RAVDO_JOBS]" > jobs.out'
PROBE = """
import os, sys
sys.path.insert(0, os.environ["RAVDO_LIB"])
from ravdo import cpu_share
with cpu_share.hold() as active:
    open("seen.out", "w").write(str(active))
"""


class Shared(unittest.TestCase):
    """A private share directory on a machine with four CPUs."""

    def setUp(self):
        self.shares = support.mkdtemp() / "cpu"
        patches = (
            mock.patch.dict(os.environ, {cpu_share.DIR_ENV: str(self.shares)}),
            mock.patch.object(cpu_share, "cpus", lambda: 4),
        )
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        os.environ.pop("RAVDO_JOBS", None)

    def registered(self) -> int:
        """How many checks hold a share now, not counting the one this asks with."""
        with cpu_share.hold() as active:
            return active - 1


class SplitTest(unittest.TestCase):
    def test_each_check_gets_its_part_rounded_up_and_at_least_one(self):
        for active, want in ((1, 4), (2, 2), (3, 2), (4, 1), (9, 1)):
            self.assertEqual(cpu_share.split(active, 4), want, active)


class HoldTest(Shared):
    def test_counts_the_checks_that_hold_a_share_now(self):
        with cpu_share.hold() as first:
            with cpu_share.hold() as second:
                self.assertEqual((first, second), (1, 2))
            self.assertEqual(self.registered(), 1)
        self.assertEqual(self.registered(), 0)

    def test_files_left_by_a_reboot_count_as_free(self):
        self.shares.mkdir(mode=0o700)
        for name in ("gate", "member-0", "member-1", "member-7"):
            (self.shares / name).write_text("left over")
        self.assertEqual(self.registered(), 0)

    def test_off_counts_nobody_and_creates_nothing(self):
        os.environ[cpu_share.DIR_ENV] = "off"
        with cpu_share.hold() as first, cpu_share.hold() as second:
            self.assertEqual((first, second), (1, 1))
        self.assertFalse(Path("off").exists())

    def test_an_unusable_directory_is_reported_and_not_shared(self):
        self.shares.write_text("a file, not a directory")
        with contextlib.redirect_stdout(io.StringIO()) as out, cpu_share.hold() as active:
            self.assertEqual(active, 1)
        self.assertIn("cpu share: off", out.getvalue())

    def test_a_symlinked_directory_is_not_trusted(self):
        target = support.mkdtemp()
        self.shares.symlink_to(target)
        with contextlib.redirect_stdout(io.StringIO()) as out, cpu_share.hold() as active:
            self.assertEqual(active, 1)
        self.assertIn("cpu share: off", out.getvalue())
        self.assertEqual(list(target.iterdir()), [])

    def test_the_default_directory_is_the_same_for_every_worktree(self):
        del os.environ[cpu_share.DIR_ENV]
        with mock.patch.dict(os.environ, {"TMPDIR": "elsewhere"}):
            self.assertEqual(cpu_share.directory(), Path(f"/tmp/ravdo-cpu-{os.getuid()}"))


class CheckShareTest(Shared):
    def seen(self, cfg, **kw) -> str:
        rc, out = run(cfg, **kw)
        self.assertEqual(rc, 0, out)
        return (cfg.root / "jobs.out").read_text().strip()

    def cfg(self):
        return project(f"[commands]\nlint = 'true'\ntest = '{SHOW}'\n")

    def test_a_check_alone_leaves_the_jobs_as_asked(self):
        cfg = self.cfg()
        self.assertEqual(self.seen(cfg), "[]")
        self.assertEqual(self.seen(cfg, jobs=4), "[4]")
        self.assertEqual(self.registered(), 0)

    def test_concurrent_checks_split_the_cpus(self):
        cfg = self.cfg()
        with cpu_share.hold():
            self.assertEqual(self.seen(cfg), "[2]")
            self.assertEqual(self.seen(cfg, jobs=4), "[2]")
            self.assertEqual(self.seen(cfg, jobs=1), "[1]")
            with cpu_share.hold(), cpu_share.hold():
                self.assertEqual(self.seen(cfg), "[1]")

    def test_a_smaller_ravdo_jobs_of_the_caller_is_kept(self):
        os.environ["RAVDO_JOBS"] = "1"
        with cpu_share.hold():
            self.assertEqual(self.seen(self.cfg()), "[1]")

    def test_the_output_says_the_cpus_are_shared(self):
        with cpu_share.hold():
            out = run(self.cfg())[1]
        self.assertIn("4 CPUs shared by 2 checks: RAVDO_JOBS=2", out)
        self.assertNotIn("shared", run(self.cfg())[1])

    def test_format_and_lint_run_before_a_share_is_taken(self):
        cfg = project("[commands]\nlint = 'python3 probe.py'\ntest = 'true'\n")
        (cfg.root / "probe.py").write_text(PROBE)
        with mock.patch.dict(os.environ, {"RAVDO_LIB": str(support.REPO / "framework" / "lib")}):
            self.assertEqual(run(cfg)[0], 0)
        self.assertEqual((cfg.root / "seen.out").read_text(), "1")  # only the probe itself

    def test_every_runner_passes_the_share_on(self):
        for label, spec in runners().items():
            with self.subTest(runner=label), cpu_share.hold():
                cfg = make(spec, f"lint = 'true'\ntest = '{SHOW}'\n")
                self.assertEqual(self.seen(cfg), "[2]")


class ReleaseTest(Shared):
    def test_a_job_past_its_timeout_leaves_no_share_behind(self):
        cfg = project("[commands]\nlint = 'true'\ntest = 'sleep 30'\n")
        rc, out = run(cfg, timeout=1)
        self.assertEqual(rc, 1, out)
        self.assertEqual(self.registered(), 0)

    def test_a_killed_check_releases_its_share_while_its_job_still_runs(self):
        cfg = project("[commands]\nlint = 'true'\ntest = 'echo $$ > job.pid; exec sleep 600'\n")
        env = {k: v for k, v in os.environ.items() if k != "RAVDO_ROOT"}
        proc = subprocess.Popen(
            [sys.executable, str(RAVDO), "check"],
            cwd=cfg.root,
            env=env,
            stdout=subprocess.DEVNULL,
        )
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        job = self.wait_for_pid(cfg.root / "job.pid")
        self.addCleanup(gone, job)
        self.addCleanup(self.kill, job)
        self.assertEqual(self.registered(), 1)
        proc.send_signal(signal.SIGKILL)
        proc.wait()
        self.assertTrue(check_conformance.alive(job), "the orphaned job was expected to live on")
        self.assertEqual(self.registered(), 0)

    def wait_for_pid(self, path: Path) -> int:
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if path.is_file() and path.read_text().strip():
                return int(path.read_text())
            time.sleep(0.05)
        self.fail("the check never started its test job")

    def kill(self, pid: int) -> None:
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)  # the one job this test started

    def test_a_bundled_runner_executable_does_not_keep_the_share(self):
        cfg = make("tools/bundled", "lint = 'true'\ntest = 'true'\n")
        self.assertEqual(run(cfg)[0], 0)
        self.assertEqual(self.registered(), 0)


if __name__ == "__main__":
    unittest.main()
