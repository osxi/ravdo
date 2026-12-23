"""RV-338: [check.suite_limit] caps the whole `test` job, judged only on an uncontended run."""

import json
import os
import unittest
from unittest import mock

import support  # noqa: F401
from ravdo import cpu_share, suite_limits
from test_check import project, run

TINY = "[check.suite_limit]\nfast = 0.001\nfull = 0.001\n"  # any real job is over this


def cfg_with(limits: str = TINY, test: str = "sleep 0.02", extra: str = ""):
    return project(f"[commands]\nlint = 'true'\ntest = '{test}'\n{limits}{extra}")


class Quiet(unittest.TestCase):
    """Not on CI, four CPUs, and nobody else on the machine unless a test says so."""

    others = 0.0

    def setUp(self):
        patches = (
            mock.patch.dict(os.environ),
            mock.patch.object(cpu_share, "cpus", lambda: 4),
            mock.patch.object(suite_limits, "others", lambda before, after: self.others),
        )
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        os.environ.pop("CI", None)
        os.environ.pop("RAVDO_JOBS", None)


class LimitTest(Quiet):
    def test_an_uncontended_run_over_the_limit_fails(self):
        cfg = cfg_with()
        rc, out = run(cfg)
        self.assertEqual(rc, 1, out)
        self.assertRegex(out, r"suite limit: test took [\d.]+s, over the fast limit of 0.001s")
        self.assertIn("FAILED: suite limit", out)
        found = json.loads((cfg.root / "reports/check/result.json").read_text())
        self.assertEqual(found["failed"], ["suite limit"])

    def test_a_run_inside_the_limit_passes_quietly(self):
        rc, out = run(cfg_with("[check.suite_limit]\nfast = 100\n"))
        self.assertEqual(rc, 0, out)
        self.assertNotIn("suite limit:", out)

    def test_the_fast_and_the_full_run_have_their_own_limit(self):
        cfg = cfg_with("[check.suite_limit]\nfast = 0.001\nfull = 100\n")
        self.assertEqual(run(cfg, full=True)[0], 0)
        self.assertEqual(run(cfg)[0], 1)
        cfg = cfg_with("[check.suite_limit]\nfast = 100\nfull = 0.001\n")
        rc, out = run(cfg, full=True)
        self.assertEqual(rc, 1, out)
        self.assertIn("over the full limit", out)

    def test_a_tier_with_no_limit_is_not_judged(self):
        cfg = cfg_with("[check.suite_limit]\nfast = 0.001\n")
        self.assertEqual(run(cfg, full=True)[0], 0)

    def test_only_the_test_job_is_timed(self):
        cfg = cfg_with("[check.suite_limit]\nfast = 5\n", extra="[check.extra]\nslow = 'true'\n")
        self.assertEqual(run(cfg)[0], 0)

    def test_a_failed_test_job_is_not_judged(self):
        rc, out = run(cfg_with(test="exit 3"))
        self.assertEqual(rc, 1)
        self.assertNotIn("suite limit:", out)

    def test_per_test_budgets_switch_off_alone(self):
        cfg = cfg_with()
        rc, out = run(cfg, limits=False)  # check --no-time-budgets
        self.assertEqual(rc, 1, out)
        self.assertIn("FAILED: suite limit", out)

    def test_unset_is_off(self):
        with mock.patch.object(suite_limits, "snapshot", side_effect=AssertionError):
            rc, out = run(cfg_with(""))
        self.assertEqual(rc, 0, out)
        self.assertNotIn("suite limit", out)


class NotJudgedTest(Quiet):
    def excused(self, reason: str, **kw):
        rc, out = run(cfg_with(), **kw)
        self.assertEqual(rc, 0, out)
        self.assertRegex(out, r"suite limit: test took [\d.]+s, over the fast limit of 0.001s")
        self.assertIn(f"not failed: {reason}", out)
        self.assertIn("All checks passed.", out)

    def test_a_busy_machine(self):
        self.others = 0.5
        self.excused("other processes used 50% of the CPUs")

    def test_a_machine_that_cannot_be_measured(self):
        self.others = None
        self.excused("this system reports no CPU times")

    def test_a_ci_runner(self):
        os.environ["CI"] = "true"
        self.excused("CI is set")

    def test_a_run_capped_below_the_cpus(self):
        self.excused("the test job had 1 of 4 CPUs", jobs=1)

    def test_a_run_that_shares_the_cpus(self):
        os.environ[cpu_share.DIR_ENV] = str(support.mkdtemp() / "cpu")
        with cpu_share.hold():
            self.excused("the test job had 2 of 4 CPUs")


class ExcuseTest(unittest.TestCase):
    def test_only_a_quiet_full_width_run_off_ci_is_judged(self):
        for jobs, share in ((None, 0.0), (4, 0.0), (8, suite_limits.BUSY)):
            self.assertIsNone(suite_limits.excuse({}, jobs, 4, share), (jobs, share))
        self.assertIsNone(suite_limits.excuse({"CI": ""}, None, 4, 0.0))
        self.assertIsNotNone(suite_limits.excuse({}, None, 4, suite_limits.BUSY + 0.01))
        self.assertIsNotNone(suite_limits.excuse({}, 3, 4, 0.0))

    def test_others_is_the_busy_time_that_is_not_our_own(self):
        before, after = (100.0, 10.0, 50.0), (140.0, 40.0, 60.0)  # busy, own, wall
        with mock.patch.object(os, "cpu_count", lambda: 4):
            self.assertAlmostEqual(suite_limits.others(before, after), 0.25)
            self.assertEqual(suite_limits.others(before, (110.0, 30.0, 60.0)), 0.0)
        self.assertIsNone(suite_limits.others(None, after))
        self.assertIsNone(suite_limits.others(before, None))

    def test_the_cpu_time_of_a_finished_job_counts_as_our_own(self):
        before = suite_limits.snapshot()
        if before is None:
            self.skipTest("no /proc/stat here")
        os.system("python3 -c 'sum(range(3_000_000))'")
        after = suite_limits.snapshot()
        self.assertGreater(after[1], before[1])
        self.assertGreater(after[2], before[2])


class SettingsTest(Quiet):
    def test_bad_settings_fail_before_the_jobs(self):
        cases = {
            "[check.suite_limit]\nfast = 0\n": "`fast` must be a number of seconds above 0",
            "[check.suite_limit]\nfull = '1'\n": "`full` must be a number of seconds above 0",
            "[check.suite_limit]\nslow = 1\n": "unknown keys: slow",
            "[check]\nsuite_limit = 5\n": "must be a table",
        }
        for limits, message in cases.items():
            with self.subTest(limits=limits):
                cfg = cfg_with(limits, test="touch ran")
                rc, out = run(cfg)
                self.assertEqual(rc, 1, out)
                self.assertIn(message, out)
                self.assertFalse((cfg.root / "ran").exists())

    def test_a_limit_with_no_test_job_fails(self):
        cfg = project(f"[commands]\nlint = 'true'\n{TINY}")
        rc, out = run(cfg)
        self.assertEqual(rc, 1, out)
        self.assertIn("no `test` job", out)


if __name__ == "__main__":
    unittest.main()
