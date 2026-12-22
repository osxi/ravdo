"""[check.time_budget]: per-test limits on the fast tier and reasoned full-only exceptions."""

import contextlib
import io
import json
import shlex
import subprocess
import unittest

import support
from ravdo import check, config

# A test command that honors the contract. secs.json holds synthetic times; a null is a test the
# runner skips itself. Nothing sleeps. ran.json lists what "ran".
RUNNER = """
import json, os
from pathlib import Path

tests = json.loads(Path("secs.json").read_text())
skip = os.environ.get("RAVDO_SKIP_TESTS")
skip = Path(skip).read_text().splitlines() if skip else []
report = os.environ.get("RAVDO_TEST_TIMES")
ran = [name for name, secs in tests.items() if name not in skip and secs is not None]
Path("ran.json").write_text(json.dumps(ran))
if report:
    with open(report, "a") as out:
        for name, secs in tests.items():
            out.write(json.dumps({"test": name, "secs": secs if name in ran else None}) + "\\n")
"""

BUDGET = '[check.time_budget]\nfast = 1\nhard = 10\nexceptions = "slow.toml"\n'
RECORD = "reports/check/test-times.json"


def project(times: dict, budget: str = BUDGET, exceptions: str = "", command: str = ""):
    root = support.mkdtemp()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    command = command or "python3 runner.py"
    toml = f"[commands]\nlint = 'true'\ntest = {json.dumps(command)}\n{budget}"
    (root / "ravdo.toml").write_text(toml)
    (root / "runner.py").write_text(RUNNER)
    (root / "slow.toml").write_text(exceptions)
    seed(root, times)
    for d in ("backlog/milestones", "docs/records/adr", "docs/records/cdr", "docs/records/cir"):
        (root / d).mkdir(parents=True)
    from ravdo import records

    records.sync(root)
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
    return config.load(root)


def seed(root, times: dict) -> None:
    (root / "secs.json").write_text(json.dumps(times))


def run(cfg, *args) -> tuple[int, str]:
    with contextlib.redirect_stdout(io.StringIO()) as out:
        rc = check.main(cfg, list(args))
    return rc, out.getvalue()


def ran(cfg) -> list[str]:
    return json.loads((cfg.root / "ran.json").read_text())


class OffTest(unittest.TestCase):
    def test_unset_key_changes_nothing(self):
        cfg = project({"t.a": 99}, budget="", command="env > env.txt")
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertNotIn("time budget", out)
        env = (cfg.root / "env.txt").read_text()
        self.assertNotIn("RAVDO_TEST_TIMES", env)
        self.assertNotIn("RAVDO_SKIP_TESTS", env)
        self.assertEqual(check.command_for(cfg, "test", False), "env > env.txt")
        self.assertFalse((cfg.root / RECORD).exists())


class LimitTest(unittest.TestCase):
    def test_one_overrun_warns_and_a_repeat_fails(self):
        cfg = project({"t.a": 2, "t.b": 0.1})
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertIn("warning: t.a took 2.00s", out)
        self.assertIn("All checks passed.", out)
        rc, out = run(cfg)
        self.assertEqual(rc, 1, out)
        self.assertIn("t.a took 2.00s", out)
        self.assertIn("FAILED: time budget", out)
        verdict = json.loads((cfg.root / "reports/check/result.json").read_text())
        self.assertEqual(verdict["failed"], ["time budget"])

    def test_an_overrun_of_another_test_only_warns(self):
        cfg = project({"t.a": 2, "t.b": 0.1})
        run(cfg)
        seed(cfg.root, {"t.a": 0.1, "t.b": 2})
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertIn("warning: t.b", out)

    def test_the_hard_limit_fails_at_once(self):
        rc, out = run(project({"t.a": 11}))
        self.assertEqual(rc, 1, out)
        self.assertIn("hard limit", out)

    def test_exactly_the_limit_passes_and_hard_is_optional(self):
        cfg = project({"t.a": 1, "t.b": 500}, budget="[check.time_budget]\nfast = 1\n")
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertNotIn("t.a took", out)
        self.assertIn("warning: t.b", out)

    def test_a_full_run_neither_judges_nor_resets_the_record(self):
        cfg = project({"t.a": 2})
        run(cfg)
        seed(cfg.root, {"t.a": 50})
        rc, out = run(cfg, "--full")
        self.assertEqual(rc, 0, out)
        self.assertNotIn("t.a took", out)
        seed(cfg.root, {"t.a": 2})
        self.assertEqual(run(cfg)[0], 1)

    def test_a_failed_test_job_records_nothing(self):
        cfg = project({"t.a": 2}, command="exit 3")
        rc, out = run(cfg)
        self.assertEqual(rc, 1)
        self.assertNotIn("time budget", out.split("== 2 job")[1])
        self.assertFalse((cfg.root / RECORD).exists())

    def test_no_time_budgets_skips_the_limits_and_leaves_the_record(self):
        cfg = project({"t.a": 50})
        rc, out = run(cfg, "--no-time-budgets")
        self.assertEqual(rc, 0, out)
        self.assertNotIn("t.a took", out)
        self.assertFalse((cfg.root / RECORD).exists())


class ExceptionTest(unittest.TestCase):
    def test_an_exception_skips_the_fast_tier_and_runs_under_full(self):
        cfg = project({"t.a": 0.1, "t.slow": 50}, exceptions='"t.slow" = "boots a server"\n')
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertEqual(ran(cfg), ["t.a"])
        rc, out = run(cfg, "--full")
        self.assertEqual(rc, 0, out)
        self.assertEqual(ran(cfg), ["t.a", "t.slow"])

    def test_plain_ravdo_test_skips_the_exception_too(self):
        cfg = project({"t.a": 0.1, "t.slow": 50}, exceptions='"t.slow" = "boots a server"\n')
        self.assertEqual(check.passthrough_main(cfg, "test", []), 0)
        self.assertEqual(ran(cfg), ["t.a"])
        self.assertEqual(check.passthrough_main(cfg, "test", ["--full"]), 0)
        self.assertEqual(ran(cfg), ["t.a", "t.slow"])

    def test_an_unknown_test_fails_fast_and_full(self):
        cfg = project({"t.a": 0.1}, exceptions='"t.gone" = "boots a server"\n')
        for args in ([], ["--full"], ["--no-time-budgets"]):
            with self.subTest(args=args):
                rc, out = run(cfg, *args)
                self.assertEqual(rc, 1, out)
                self.assertIn("unknown test t.gone", out)

    def test_an_exception_without_a_one_line_reason_fails(self):
        for text in ('"t.a" = ""\n', '"t.a" = "  "\n', '"t.a" = 3\n', '"t.a" = "a\\nb"\n'):
            with self.subTest(text=text):
                rc, out = run(project({"t.a": 0.1}, exceptions=text))
                self.assertEqual(rc, 1, out)
                self.assertIn("t.a", out)
                self.assertIn("reason", out)
                self.assertIn("FAILED: time budget", out)

    def test_a_runner_that_ignores_the_skip_list_fails(self):
        cfg = project({"t.a": 0.1}, exceptions='"t.a" = "boots a server"\n')
        (cfg.root / "runner.py").write_text(RUNNER.replace("name not in skip and ", ""))
        rc, out = run(cfg)
        self.assertEqual(rc, 1, out)
        self.assertIn("t.a ran in the fast tier", out)


class SetupTest(unittest.TestCase):
    def test_a_test_command_that_writes_no_report_fails(self):
        cfg = project({"t.a": 0.1})
        self.assertEqual(run(cfg)[0], 0)
        (cfg.root / "runner.py").write_text("")  # the last report must not be judged again
        rc, out = run(cfg)
        self.assertEqual(rc, 1, out)
        self.assertIn("no test times", out)

    def test_a_malformed_report_fails(self):
        for line in ("nope", '{"test": "t.a"}', '{"test": "t.a", "secs": "1"}', "[]"):
            with self.subTest(line=line):
                command = f'echo {shlex.quote(line)} > "$RAVDO_TEST_TIMES"'
                rc, out = run(project({}, command=command))
                self.assertEqual(rc, 1, out)
                self.assertIn("line 1", out)

    def test_a_compound_command_gets_the_variables(self):
        command = "true && python3 runner.py && true"
        rc, out = run(project({"t.a": 11}, command=command))
        self.assertEqual(rc, 1, out)
        self.assertIn("hard limit", out)

    def test_bad_settings_fail_before_the_jobs(self):
        cases = [
            "[check.time_budget]\nhard = 5\n",
            "[check.time_budget]\nfast = 0\n",
            "[check.time_budget]\nfast = true\n",
            "[check.time_budget]\nfast = 5\nhard = 2\n",
            "[check.time_budget]\nfast = 5\nhrad = 9\n",
            '[check.time_budget]\nfast = 5\nexceptions = "missing.toml"\n',
            "[check]\ntime_budget = 5\n",
        ]
        for budget in cases:
            with self.subTest(budget=budget):
                rc, out = run(project({"t.a": 0.1}, budget=budget))
                self.assertEqual(rc, 1, out)
                self.assertIn("FAILED: time budget", out)
                self.assertNotIn("job(s)", out)

    def test_plain_ravdo_test_refuses_bad_settings(self):
        cfg = project({"t.a": 0.1}, budget="[check.time_budget]\nfast = 0\n")
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(check.passthrough_main(cfg, "test", []), 2)
        self.assertIn("`fast`", err.getvalue())

    def test_budgets_without_a_test_command_fail(self):
        cfg = project({"t.a": 0.1})
        cfg.data["commands"]["test"] = ""
        rc, out = run(cfg)
        self.assertEqual(rc, 1, out)
        self.assertIn("FAILED: time budget", out)


if __name__ == "__main__":
    unittest.main()
