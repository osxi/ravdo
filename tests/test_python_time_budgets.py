"""RV-351: the Python preset's `test` command keeps the time budget contract (checks.md).

The unittest classes run everywhere. The pytest classes repeat them with a real pytest and are
skipped where the interpreter running the tests has none; ravdo does not depend on it.
"""

import importlib.util
import json
import os
import shutil
import subprocess
import unittest

import support
from test_time_budgets import project, run

PRESET = support.REPO / "framework" / "presets" / "python"
COMMAND = "sh .ravdo/presets/python/python-tool test"
REPORT = "reports/check/test-report.jsonl"

# Synthetic tests, run by either runner. Only test_slow takes time.
DEMO = """
import os
import time
import unittest
from pathlib import Path

import app  # a root-level module: the runner must leave the project importable


class DemoTest(unittest.TestCase):
    def test_environment(self):
        self.assertEqual(app.VALUE, 1)
        self.assertFalse("RAVDO_TEST_TIMES" in os.environ)
        self.assertFalse("RAVDO_SKIP_TESTS" in os.environ)

    def test_slow(self):
        time.sleep(0.8)

    @unittest.skip("synthetic")
    def test_skipped(self):
        pass


class ListedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Path("class-set-up").touch()

    def test_listed(self):
        Path("listed-ran").touch()
"""


class UnittestBudgetTest(unittest.TestCase):
    files: dict[str, str] = {}
    command = COMMAND
    extra: tuple[str, ...] = ()  # the runner args in `command`, for tool()
    listed = "test_demo.ListedTest.test_listed"
    slow = "test_demo.DemoTest.test_slow"
    skipped = "test_demo.DemoTest.test_skipped"
    environment = "test_demo.DemoTest.test_environment"

    def build(self, *exceptions: str, demo: str = DEMO):
        entries = "".join(f'"{name}" = "synthetic"\n' for name in exceptions)
        budget = '[check.time_budget]\nfast = 0.5\nexceptions = "slow.toml"\n'
        cfg = project({}, budget=budget, exceptions=entries, command=self.command)
        shutil.copytree(PRESET, cfg.root / ".ravdo" / "presets" / "python")
        for name, body in {"app.py": "VALUE = 1\n", "test_demo.py": demo, **self.files}.items():
            (cfg.root / name).write_text(body)
        return cfg

    def times(self, cfg) -> dict:
        lines = (cfg.root / REPORT).read_text(encoding="utf-8").splitlines()
        return {entry["test"]: entry["secs"] for entry in map(json.loads, lines)}

    def tool(self, cfg, **env):
        return subprocess.run(
            ["sh", ".ravdo/presets/python/python-tool", "test", *self.extra],
            cwd=cfg.root,
            env={**os.environ, **env},
            capture_output=True,
            text=True,
        )

    def test_check_warns_on_a_slow_test_and_skips_a_listed_one(self):
        cfg = self.build(self.listed)
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertIn(f"warning: {self.slow} took", out)
        self.assertFalse((cfg.root / "listed-ran").exists(), out)
        self.assertFalse((cfg.root / "class-set-up").exists(), out)
        times = self.times(cfg)
        self.assertIsNone(times[self.listed])
        self.assertIsNone(times[self.skipped])
        self.assertIsNotNone(times[self.environment])

    @support.slow
    def test_a_full_run_runs_the_listed_test(self):
        cfg = self.build(self.listed, self.skipped)
        rc, out = run(cfg, "--full")
        self.assertEqual(rc, 0, out)
        self.assertTrue((cfg.root / "listed-ran").exists(), out)
        self.assertIsNotNone(self.times(cfg)[self.listed])

    @support.slow
    def test_a_skip_list_alone_is_kept(self):
        cfg = self.build(self.listed)
        (cfg.root / "skip.txt").write_text(f"{self.listed}\n")
        done = self.tool(cfg, RAVDO_SKIP_TESTS=str(cfg.root / "skip.txt"))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertFalse((cfg.root / "listed-ran").exists())
        self.assertFalse((cfg.root / REPORT).exists())

    @support.slow
    def test_listing_every_test_passes(self):
        cfg = self.build(self.listed, self.slow, self.skipped, self.environment)
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertFalse((cfg.root / "listed-ran").exists(), out)

    @support.slow
    def test_a_failing_test_still_fails(self):
        cfg = self.build(demo=DEMO.replace("app.VALUE, 1", "app.VALUE, 2"))
        rc, out = run(cfg)
        self.assertEqual(rc, 1, out)
        self.assertIn("FAILED: test", out)

    @support.slow
    def test_an_unknown_exception_still_fails(self):
        rc, out = run(self.build("test_demo.DemoTest.test_gone"))
        self.assertEqual(rc, 1, out)
        self.assertIn("unknown test test_demo.DemoTest.test_gone", out)


@unittest.skipUnless(importlib.util.find_spec("pytest"), "pytest is not installed")
class PytestBudgetTest(UnittestBudgetTest):
    files = {"conftest.py": ""}
    listed = "test_demo.py::ListedTest::test_listed"
    slow = "test_demo.py::DemoTest::test_slow"
    skipped = "test_demo.py::DemoTest::test_skipped"
    environment = "test_demo.py::DemoTest::test_environment"

    @support.slow
    def test_a_skipped_subtest_leaves_its_test_timed(self):
        if not importlib.util.find_spec("_pytest.subtests"):
            self.skipTest("needs pytest 9 subtests")
        body = """
import pytest


def test_parent(subtests):
    with subtests.test("skipped"):
        pytest.skip("synthetic")
"""
        cfg = self.build()
        (cfg.root / "test_sub.py").write_text(body)
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertIsNotNone(self.times(cfg)["test_sub.py::test_parent"])

    @support.slow
    def test_deselected_tests_are_reported_and_an_xfail_is_timed(self):
        body = """
import pytest


@pytest.mark.xfail
def test_xfail():
    assert False


def test_left_out():
    pass
"""
        cfg = self.build()
        (cfg.root / "test_marks.py").write_text(body)
        (cfg.root / "pytest.ini").write_text("[pytest]\naddopts = -k 'not left_out'\n")
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        times = self.times(cfg)
        self.assertIsNone(times["test_marks.py::test_left_out"])
        self.assertIsNotNone(times["test_marks.py::test_xfail"])


XDIST_DEMO = """
import time

import pytest


@pytest.mark.xdist_group("g")
def test_grouped(worker_id):
    assert worker_id.startswith("gw")  # it ran in a worker
    time.sleep(0.1)


@pytest.mark.xdist_group("g")
def test_grouped_listed():
    raise AssertionError("listed, so not run")


@pytest.mark.parametrize("value", ["x@y"])
def test_at_sign(value):
    pass


def test_left_out():
    pass
"""


@unittest.skipUnless(
    importlib.util.find_spec("pytest") and importlib.util.find_spec("xdist"),
    "pytest-xdist is not installed",
)
class XdistBudgetTest(PytestBudgetTest):
    """The pytest cases again, every test run by one of two workers."""

    command = f"{COMMAND} -n 2"
    extra = ("-n", "2")

    @support.slow
    def test_every_test_is_reported_once_in_every_distribution(self):
        ids = [
            "test_x.py::test_grouped",
            "test_x.py::test_grouped_listed",
            "test_x.py::test_at_sign[x@y]",
            "test_x.py::test_left_out",
        ]
        for dist in ("load", "loadgroup", "each"):
            with self.subTest(dist=dist):
                cfg = self.build(ids[1], demo="")
                (cfg.root / "test_x.py").write_text(XDIST_DEMO)
                (cfg.root / "pytest.ini").write_text(
                    f"[pytest]\naddopts = --dist {dist} -k 'not left_out'\n"
                )
                rc, out = run(cfg)
                self.assertEqual(rc, 0, out)
                lines = (cfg.root / REPORT).read_text(encoding="utf-8").splitlines()
                self.assertEqual(sorted(json.loads(line)["test"] for line in lines), sorted(ids))
                times = self.times(cfg)
                self.assertIsNotNone(times[ids[0]])
                self.assertIsNone(times[ids[1]])
                self.assertIsNotNone(times[ids[2]])
                self.assertIsNone(times[ids[3]])


class HelperNameTest(unittest.TestCase):
    def test_pytest_does_not_collect_the_preset_files(self):
        # A project's own norecursedirs replaces the default that hides .ravdo/.
        found = [*PRESET.glob("test*.py"), *PRESET.glob("*_test.py")]
        self.assertEqual(found, [])


class DryRunTest(unittest.TestCase):
    """The helper is used only when a budget variable is set; uv projects go through uv."""

    def command(self, lock: bool, **env) -> str:
        root = support.mkdtemp()
        if lock:
            (root / "uv.lock").write_text("")
        done = subprocess.run(
            ["sh", str(PRESET / "python-tool"), "test", "-v"],
            cwd=root,
            env={**os.environ, "PYTHON_TOOL_DRY": "1", **env},
            capture_output=True,
            text=True,
            check=True,
        )
        return done.stdout.strip()

    def test_the_helper_runs_only_for_a_budget(self):
        unset = {"RAVDO_TEST_TIMES": "", "RAVDO_SKIP_TESTS": ""}
        self.assertTrue(self.command(False, **unset).endswith("-m unittest discover -v"))
        for name in unset:
            out = self.command(False, **{**unset, name: "times"})
            self.assertTrue(out.endswith("/budget_runner.py unittest -v"), out)

    def test_a_uv_project_runs_the_helper_through_uv(self):
        out = self.command(True, RAVDO_TEST_TIMES="times")
        self.assertTrue(out.startswith("uv run --locked python "), out)
        self.assertTrue(out.endswith("/budget_runner.py unittest -v"), out)


if __name__ == "__main__":
    unittest.main()
