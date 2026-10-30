import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path

import support  # noqa: F401
from ravdo import check, config


def project(toml: str) -> config.Config:
    root = Path(tempfile.mkdtemp())
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / "ravdo.toml").write_text(toml)
    for d in ("backlog/milestones", "docs/records/adr", "docs/records/cdr", "docs/records/cir"):
        (root / d).mkdir(parents=True)
    from ravdo import records

    records.sync(root)
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
    return config.load(root)


def run(cfg, **kw) -> tuple[int, str]:
    with contextlib.redirect_stdout(io.StringIO()) as out:
        rc = check.run(cfg, **kw)
    return rc, out.getvalue()


class CheckTest(unittest.TestCase):
    def test_passes_and_prints_the_result_line(self):
        cfg = project('[commands]\nlint = "true"\ntest = "true"\n')
        rc, out = run(cfg)
        self.assertEqual(rc, 0)
        self.assertIn("All checks passed.", out)

    def test_a_failing_job_prints_its_log_and_a_failed_line(self):
        cfg = project('[commands]\nlint = "true"\ntest = "echo boom-output; exit 3"\n')
        rc, out = run(cfg)
        self.assertEqual(rc, 1)
        self.assertIn("boom-output", out)
        self.assertIn("FAILED: test", out)
        self.assertNotIn("All checks passed.", out)

    def test_full_uses_test_full_and_unset_commands_are_skipped(self):
        cfg = project('[commands]\ntest = "exit 1"\ntest_full = "true"\n')
        self.assertEqual(run(cfg)[0], 1)
        rc, out = run(cfg, full=True)
        self.assertEqual(rc, 0)
        self.assertIn("skip    lint", out)

    def test_extra_jobs_run_too(self):
        cfg = project('[commands]\nlint = "true"\ntest = "true"\n[check.extra]\nleak = "exit 2"\n')
        rc, out = run(cfg)
        self.assertEqual(rc, 1)
        self.assertIn("FAILED: leak", out)

    def test_a_job_past_the_timeout_is_killed_and_fails(self):
        cfg = project('[commands]\nlint = "sleep 30"\ntest = "true"\n')
        rc, out = run(cfg, timeout=1)
        self.assertEqual(rc, 1)
        self.assertIn("FAILED: lint", out)

    def test_quick_steps_stop_the_run(self):
        cfg = project('[commands]\nlint = "true"\n')
        (cfg.root / "docs/records/adr/0001-x.md").write_text("no frontmatter\n")
        rc, out = run(cfg)
        self.assertEqual(rc, 1)
        self.assertIn("FAILED: records", out)

    def test_passthrough_runs_the_command_with_extra_args(self):
        cfg = project('[commands]\nformat = "true"\n')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check.passthrough(cfg, "format", []), 0)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(check.passthrough(cfg, "shot", []), 2)  # not configured


if __name__ == "__main__":
    unittest.main()
