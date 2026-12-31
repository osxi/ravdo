"""RV-436: a run that starts too many processes, or has a new expensive test, says so and fails."""

import contextlib
import io
import json
import os
import sys
import unittest
from unittest import mock

import run
import suite_budget
import support
from ravdo import cpu_share, suite_limits

LISTED_TESTS_AT_MOST = 15

SLEEPS = """import time, unittest
class T(unittest.TestCase):
    def test_sleeps(self):
        time.sleep(0.05)
"""

NAME = "test_sample.T.test_sleeps"


def row(name: str, secs: float | None, cpu: float) -> dict:
    return {"test": name, "secs": secs, "cpu": cpu}


class ExpensiveTest(unittest.TestCase):
    """Synthetic rows; the limit is 8 s."""

    def setUp(self):
        self.budget = suite_budget.Budget({}, 8, frozenset({"m.T.known"}))

    def test_wall_time_and_cpu_time_each_name_a_test(self):
        rows = [row("m.T.sleeps", 10, 0.1), row("m.T.spins", 5, 10), row("m.T.cheap", 7.9, 7.9)]
        self.assertEqual(
            suite_budget.expensive(self.budget, rows),
            [
                "expensive test: m.T.sleeps took 10.0 s and 0.1 CPU s, over the limit of 8 s",
                "expensive test: m.T.spins took 5.0 s and 10.0 CPU s, over the limit of 8 s",
            ],
        )

    def test_a_listed_test_a_skipped_one_and_time_outside_tests_are_not_named(self):
        rows = [
            row("m.T.known", 20, 20),
            row("m.T.skipped", None, 0.0),
            {"module": "m", "phase": "outside tests", "secs": 30, "cpu": 30},
        ]
        self.assertEqual(suite_budget.expensive(self.budget, rows), [])

    def test_a_listed_test_leaves_the_list_only_when_it_is_clearly_cheap(self):
        self.assertEqual(suite_budget.cheap_again(self.budget, [row("m.T.known", 7, 1)]), [])
        self.assertEqual(suite_budget.cheap_again(self.budget, [row("m.T.known", None, 0)]), [])
        self.assertEqual(
            suite_budget.cheap_again(self.budget, [row("m.T.known", 3, 2)]),
            ["expensive test: m.T.known took 3.0 s and 2.0 CPU s; take it off the list"],
        )


class SuiteRunTest(unittest.TestCase):
    """Real runs of one small module: an idle machine with two CPUs unless a test says so."""

    others = 0.0
    background = 0.0

    def setUp(self):
        self.directory = support.mkdtemp()
        (self.directory / "test_sample.py").write_text(SLEEPS)
        for patch in (
            mock.patch.dict(os.environ, {"RAVDO_JOBS": "2"}),
            mock.patch.object(cpu_share, "cpus", lambda: 2),
            mock.patch.object(suite_limits, "others", lambda before, after: self.others),
            mock.patch.object(suite_budget, "background_rate", lambda: self.background),
            mock.patch.object(run, "process_count", mock.Mock(side_effect=[1000, 1500])),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        for name in ("CI", "COVERAGE_PROCESS_START"):
            os.environ.pop(name, None)

    def go(
        self, *args: str, processes: int = 400, test_secs: float = 60, listed: tuple[str, ...] = ()
    ) -> tuple[int, str]:
        (self.directory / suite_budget.NAME).write_text(
            json.dumps(
                {
                    "processes": {"fast": processes, "full": processes},
                    "test_secs": test_secs,
                    "expensive_tests": listed,
                }
            )
        )
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = run.main(list(args), directory=self.directory)
        return code, out.getvalue()

    def test_a_total_over_the_budget_fails_and_is_shown(self):
        code, out = self.go("--full")
        self.assertEqual(code, 1, out)
        self.assertIn("process budget: the run started 500 processes, over the full budget", out)
        self.assertRegex(out.splitlines()[-1], r"CPU s: FAILED: process budget$")

    def test_a_total_inside_the_budget_passes_and_is_shown(self):
        code, out = self.go("--full", processes=500)
        self.assertEqual(code, 0, out)
        self.assertIn("processes: 500 (full budget 500)", out)

    def test_an_expensive_test_fails_by_name(self):
        code, out = self.go("--full", processes=500, test_secs=0.02)
        self.assertEqual(code, 1, out)
        self.assertRegex(out, rf"expensive test: {NAME} took 0\.\d s and 0\.\d CPU s, over")
        self.assertRegex(out.splitlines()[-1], r"CPU s: FAILED: expensive test$")

    def excused(self, reason: str, *args: str) -> None:
        code, out = self.go(*args, test_secs=0.02)
        self.assertEqual(code, 0, out)
        self.assertIn("process budget: the run started 500 processes", out)
        self.assertIn(f"expensive test: {NAME}", out)
        self.assertEqual(out.count(f"; not failed: {reason}"), 2, out)

    def test_the_fast_tier_reports_and_does_not_fail(self):
        self.excused("only a full run fails")

    def test_a_hosted_runner_is_not_judged(self):
        os.environ["CI"] = "true"
        self.excused("CI is set", "--full")

    def test_a_run_with_part_of_the_cpus_is_not_judged(self):
        os.environ["RAVDO_JOBS"] = "1"
        self.excused("the test job had 1 of 2 CPUs", "--full")

    def test_a_busy_machine_is_not_judged(self):
        self.others = 0.5
        self.excused("other processes used 50% of the CPUs", "--full")

    def test_a_coverage_run_is_not_judged(self):
        os.environ["COVERAGE_PROCESS_START"] = "rc"
        self.excused("coverage is being measured", "--full")

    def test_programs_that_started_the_excess_excuse_the_total(self):
        self.background = 100_000
        code, out = self.go("--full")
        self.assertEqual(code, 0, out)
        self.assertIn("not failed: other programs start 100,000 processes a second", out)

    def test_programs_that_started_only_a_part_of_the_excess_do_not_excuse_it(self):
        self.background = suite_budget.QUIET_PROCESSES_PER_SECOND + 1
        code, out = self.go("--full")
        self.assertEqual(code, 1, out)
        self.assertRegex(out.splitlines()[-1], r"CPU s: FAILED: process budget$")

    def test_other_programs_do_not_excuse_an_expensive_test(self):
        self.background = 100_000
        code, out = self.go("--full", test_secs=0.02)
        self.assertEqual(code, 1, out)
        self.assertRegex(out.splitlines()[-1], r"CPU s: FAILED: expensive test$")

    def test_only_a_judged_run_of_all_modules_names_a_listed_test_that_is_cheap(self):
        _, out = self.go("--full", processes=500, listed=(NAME,))
        self.assertIn("take it off the list", out)
        for others, args in ((0.0, ["--full", "test_sample"]), (0.0, []), (0.5, ["--full"])):
            with self.subTest(others=others, args=args):
                self.others = others
                run.process_count.side_effect = [1000, 1500]
                _, out = self.go(*args, processes=500, listed=(NAME,))
                self.assertNotIn("take it off the list", out)

    def test_named_modules_have_no_total_to_judge(self):
        code, out = self.go("--full", "test_sample")
        self.assertEqual(code, 0, out)
        self.assertNotIn("process", out)

    def test_a_failed_suite_is_not_judged(self):
        (self.directory / "test_sample.py").write_text(SLEEPS + "        self.fail('synthetic')\n")
        code, out = self.go("--full", test_secs=0.02)
        self.assertEqual(code, 1, out)
        self.assertNotIn("processes", out)
        self.assertNotIn("expensive test", out)

    def test_a_system_without_the_counter_says_so_and_passes(self):
        run.process_count.side_effect = [None, None]
        code, out = self.go("--full")
        self.assertEqual(code, 0, out)
        self.assertIn("processes: not available", out)


class ModuleExitTest(unittest.TestCase):
    @unittest.skipIf(sys.version_info < (3, 12), "unittest accepts an empty module before 3.12")
    def test_a_module_without_tests_fails(self):
        directory = support.mkdtemp()
        (directory / "test_empty.py").write_text("import unittest\n")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = run.main(["test_empty"], directory=directory)
        self.assertEqual(code, 1, out.getvalue())
        self.assertIn("NO TESTS RAN", out.getvalue())


class BackgroundRateTest(unittest.TestCase):
    def test_it_is_the_growth_of_the_counter_per_second(self):
        with (
            mock.patch.object(run, "process_count", mock.Mock(side_effect=[100, 140])),
            mock.patch.object(suite_budget.time, "sleep") as sleep,
        ):
            self.assertEqual(suite_budget.background_rate(), 40 / suite_budget.SAMPLE_SECS)
        sleep.assert_called_once_with(suite_budget.SAMPLE_SECS)


class TrackedBudgetTest(unittest.TestCase):
    def setUp(self):
        self.budget = suite_budget.load(run.HERE)

    def test_background_programs_below_the_quiet_rate_fit_in_the_margin(self):
        longest_full_run = 420
        margin = self.budget.processes["full"] * (1 - 1 / 1.03)
        self.assertLess(suite_budget.QUIET_PROCESSES_PER_SECOND * longest_full_run, margin)

    def test_every_listed_test_exists(self):
        loader = unittest.TestLoader()
        for name in sorted(self.budget.listed):
            loader.loadTestsFromName(name)
        self.assertEqual(loader.errors, [])

    def test_the_list_of_expensive_tests_may_only_shrink(self):
        self.assertLessEqual(
            len(self.budget.listed),
            LISTED_TESTS_AT_MOST,
            "make the new test cheaper instead of listing it (CONTRIBUTING.md, Suite budget)",
        )


if __name__ == "__main__":
    unittest.main()
