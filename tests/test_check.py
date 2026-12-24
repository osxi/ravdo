import contextlib
import io
import json
import os
import subprocess
import unittest
from unittest import mock
from unittest.mock import patch

import support  # noqa: F401
from ravdo import check, config


def project(toml: str) -> config.Config:
    root = support.mkdtemp()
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

    def test_result_line_names_every_unconfigured_job(self):
        cases = [
            ("", "lint, test"),
            ('[commands]\ntest = "true"\n', "lint"),
            ('[commands]\nlint = "true"\n', "test"),
            (
                '[commands]\nlint = "true"\ntest = "true"\n'
                '[check]\njobs = ["lint", "test", "audit", "audit"]\n',
                "audit",
            ),
        ]
        for toml, missing in cases:
            with self.subTest(missing=missing):
                rc, out = run(project(toml))
                self.assertEqual(rc, 0, out)
                self.assertNotIn("All checks passed.", out)
                self.assertRegex(
                    out.splitlines()[-1],
                    rf"^Checks passed; not configured: {missing}\. \(\d+s\)$",
                )

    def test_the_verdict_is_left_for_resume(self):
        cfg = project('[commands]\nlint = "true"\ntest = "exit 3"\n')
        run(cfg)
        found = json.loads((cfg.root / "reports/check/result.json").read_text())
        self.assertEqual(found, {"passed": False, "failed": ["test"], "full": False})

    def test_full_uses_test_full_and_unset_commands_are_skipped(self):
        cfg = project('[commands]\ntest = "exit 1"\ntest_full = "true"\n')
        self.assertEqual(run(cfg)[0], 1)
        rc, out = run(cfg, full=True)
        self.assertEqual(rc, 0)
        self.assertIn("skip    lint", out)
        self.assertIn("Checks passed; not configured: lint.", out.splitlines()[-1])
        self.assertNotIn("All checks passed.", out)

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

    def scanned(self, toml: str) -> config.Config:
        """A project whose privacy scan has one finding."""
        cfg = project(toml)
        (cfg.root / "package.json").write_text('{"author": "someone@corp.test"}\n')  # privacy-ok
        return cfg

    def result(self, cfg: config.Config) -> dict:
        return json.loads((cfg.root / "reports/check/result.json").read_text())

    def test_a_scan_finding_still_runs_the_jobs_and_fails_the_check(self):
        toml = (
            '[commands]\nformat_check = "touch formatted"\nlint = "touch linted"\n'
            'test = "touch tested"\n'
        )
        cfg = self.scanned(toml)
        rc, out = run(cfg)
        self.assertEqual(rc, 1)
        for marker in ("formatted", "linted", "tested"):
            self.assertTrue((cfg.root / marker).exists(), marker)
        self.assertIn("ok      test", out)
        self.assertGreater(out.index("FAILED: privacy scan"), out.index("ok      test"))
        self.assertNotIn("All checks passed.", out)
        self.assertNotIn("Checks passed", out)
        self.assertEqual(
            self.result(cfg), {"passed": False, "failed": ["privacy scan"], "full": False}
        )

    def test_a_scan_finding_and_a_failing_test_are_both_reported(self):
        cfg = self.scanned('[commands]\nlint = "true"\ntest = "exit 3"\n')
        self.assertEqual(run(cfg)[0], 1)
        self.assertEqual(self.result(cfg)["failed"], ["privacy scan", "test"])

    def test_a_scan_finding_does_not_let_test_run_after_a_failed_lint(self):
        cfg = self.scanned('[commands]\nlint = "exit 3"\ntest = "touch ran"\n')
        self.assertEqual(run(cfg)[0], 1)
        self.assertFalse((cfg.root / "ran").exists())
        self.assertEqual(self.result(cfg)["failed"], ["privacy scan", "lint"])

    def test_a_later_quick_step_still_stops_the_run_after_a_scan_finding(self):
        cfg = self.scanned('[commands]\nlint = "touch ran"\n')
        (cfg.root / "docs/records/adr/0001-x.md").write_text("no frontmatter\n")
        rc, out = run(cfg)
        self.assertEqual(rc, 1)
        self.assertFalse((cfg.root / "ran").exists())
        self.assertIn("FAILED: privacy scan", out)
        self.assertIn("FAILED: records", out)
        self.assertEqual(self.result(cfg)["failed"], ["privacy scan", "records"])

    def test_a_scan_finding_stays_failed_when_the_runner_fails(self):
        cfg = self.scanned('[commands]\nlint = "true"\ntest = "true"\n')
        with patch.object(check, "execute", side_effect=check.adapter.AdapterError("broken")):
            self.assertEqual(run(cfg)[0], 1)
        self.assertEqual(self.result(cfg)["failed"], ["privacy scan", "check runner"])

    def test_passthrough_runs_the_command_with_extra_args(self):
        cfg = project('[commands]\nformat = "true"\n')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check.passthrough(cfg, "format", []), 0)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(check.passthrough(cfg, "shot", []), 2)  # not configured

    def test_smoke_is_never_a_check_job(self):
        cfg = project('[commands]\nlint = "true"\ntest = "true"\nsmoke = "exit 1"\n')
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertIn("All checks passed.", out)
        self.assertNotIn("smoke", out)

    def test_jobs_caps_how_many_run_at_once(self):
        # each job takes the same lock directory: a second concurrent job fails on mkdir
        job = "mkdir lock-dir && sleep 0.3 && rmdir lock-dir"
        toml = f'[commands]\nlint = "{job}"\ntest = "{job}"\n[check.extra]\nthird = "{job}"\n'
        rc, out = run(project(toml), jobs=1)
        self.assertEqual(rc, 0, out)
        self.assertEqual(out.count("ok      "), 3)

    def test_default_runs_every_job_at_once(self):
        # each job waits until all three have started, so it only passes when they overlap
        wait = (
            "touch started-$$; for i in $(seq 100); "
            "do [ $(ls started-* | wc -l) -ge 3 ] && exit 0; sleep 0.1; done; exit 1"
        )
        extra = f'[check.extra]\nsecond = "{wait}"\nthird = "{wait}"\n'
        rc, out = run(project(f'[commands]\nlint = "true"\ntest = "{wait}"\n{extra}'))
        self.assertEqual(rc, 0, out)

    def test_a_failed_lint_stops_before_test_and_the_other_jobs(self):
        toml = (
            '[commands]\nlint = "exit 3"\ntest = "touch ran"\n[check.extra]\nleak = "touch ran"\n'
        )
        cfg = project(toml)
        rc, out = run(cfg)
        self.assertEqual(rc, 1)
        self.assertFalse((cfg.root / "ran").exists())
        self.assertIn("FAILED: lint", out)
        self.assertIn("not run: test, leak", out)
        self.assertNotIn("All checks passed.", out)
        found = json.loads((cfg.root / "reports/check/result.json").read_text())
        self.assertEqual(found, {"passed": False, "failed": ["lint"], "full": False})

    def test_format_check_and_lint_both_report_before_test_is_skipped(self):
        toml = '[commands]\nformat_check = "exit 4"\nlint = "exit 3"\ntest = "touch ran"\n'
        cfg = project(toml)
        rc, out = run(cfg)
        self.assertEqual(rc, 1)
        self.assertFalse((cfg.root / "ran").exists())
        self.assertIn("FAILED: format_check", out)
        self.assertIn("FAILED: lint", out)

    def test_format_and_lint_finish_before_test_starts(self):
        toml = (
            '[commands]\nformat_check = "sleep 0.2; touch formatted"\n'
            'lint = "sleep 0.2; touch linted"\ntest = "test -f formatted && test -f linted"\n'
        )
        rc, out = run(project(toml))
        self.assertEqual(rc, 0, out)
        self.assertIn("All checks passed.", out)

    def test_format_is_never_run_by_check_and_an_unset_format_check_is_not_missed(self):
        cfg = project('[commands]\nformat = "touch rewrote"\nlint = "true"\ntest = "true"\n')
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertIn("All checks passed.", out)
        self.assertNotIn("format", out)
        self.assertFalse((cfg.root / "rewrote").exists())

    def test_format_and_lint_are_timed_before_test_starts(self):
        # telemetry takes the time of a record as the end of the run, so it cannot wait for `test`
        cfg = project('[commands]\nlint = "true"\ntest = "test -f lint-recorded"\n')

        def record(cfg, name, *args):
            (cfg.root / f"{name}-recorded").touch()

        with mock.patch.object(check.telemetry, "record_timing", record):
            rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertTrue((cfg.root / "test-recorded").exists())

    def test_parse_check_args(self):
        self.assertEqual(check.parse_args([]), (False, None, None))
        self.assertEqual(
            check.parse_args(["--full", "--jobs", "4", "--timeout", "9"]), (True, 9, 4)
        )
        with self.assertRaises(SystemExit):
            check.parse_args(["--jobs", "0"])
        with self.assertRaises(SystemExit):
            check.parse_args(["--jobs"])

    @patch.dict(os.environ)
    def test_test_jobs_reaches_the_command_as_ravdo_jobs(self):
        os.environ.pop("RAVDO_JOBS", None)
        cfg = project('[commands]\ntest = "echo $RAVDO_JOBS > jobs.out"\n')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check.passthrough_main(cfg, "test", ["--jobs", "3"]), 0)
        self.assertEqual((cfg.root / "jobs.out").read_text().strip(), "3")
        with contextlib.redirect_stdout(io.StringIO()):
            check.passthrough_main(cfg, "test", [])
        self.assertEqual((cfg.root / "jobs.out").read_text().strip(), "")


if __name__ == "__main__":
    unittest.main()
