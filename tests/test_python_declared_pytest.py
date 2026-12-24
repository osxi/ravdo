"""RV-379: a declared pytest runs the tests, and a run with no tests is named, not passed.

Most cases use a synthetic `pytest` package, which shows what the wrapper does with pytest's exit
status. The RealPytest cases need an installed pytest and are skipped without one.
"""

import importlib.util
import os
import shlex
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

import support
from test_check import project, run

PRESETS = support.REPO / "framework" / "presets"
HELPER = PRESETS / "python" / "python-tool"
TOML = '[commands]\nlint = "true"\ntest = "sh $PRESETS/python/python-tool test"\n'
GROUP = '[project]\nname = "demo"\n[dependency-groups]\ndev = ["pytest>=8"]\n'
NOT_INSTALLED = "pytest is declared but not installed; run .ravdo/ravdo setup"
SKIP = r"Checks passed; no tests ran: test\."

PASSING = (
    "import unittest\n\n\nclass OkTest(unittest.TestCase):\n    def test_ok(self):\n        pass\n"
)
BROKEN_SETUP = (
    "import unittest\n\n\nclass BrokenTest(unittest.TestCase):\n"
    "    @classmethod\n    def setUpClass(cls):\n        raise ValueError('synthetic')\n\n"
    "    def test_never(self):\n        pass\n"
)
SKIPPED = (
    "import unittest\n\n\nclass SkipTest(unittest.TestCase):\n"
    "    @unittest.skip('synthetic')\n    def test_skipped(self):\n        pass\n"
)
STUB_MAIN = """import os, sys
print("stub pytest ran")
sys.exit(int(os.environ.get("STUB_PYTEST_EXIT", "0")))
"""


class Project(unittest.TestCase):
    """A project checked with only sh, grep, git and one interpreter on PATH."""

    interpreter = sys.executable
    # -S leaves out site-packages, so a pytest of this machine is never found.
    flags = "-S"

    def setUp(self):
        self.base = support.mkdtemp()
        self.bin = self.base / "bin"
        self.bin.mkdir()
        for name in ("sh", "git", "grep"):
            (self.bin / name).symlink_to(shutil.which(name))
        shim = f'#!/bin/sh\nexec {shlex.quote(self.interpreter)} {self.flags} "$@"\n'
        (self.bin / "python3").write_text(shim)
        (self.bin / "python3").chmod(0o755)
        env = {"PATH": str(self.bin), "PRESETS": str(PRESETS), "PYTHONPATH": ""}
        patcher = patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)

    def stub_pytest(self, exit_status=0):
        package = self.base / "stub" / "pytest"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("")
        (package / "__main__.py").write_text(STUB_MAIN)
        os.environ["PYTHONPATH"] = str(package.parent)
        os.environ["STUB_PYTEST_EXIT"] = str(exit_status)

    def project(self, files, toml=TOML):
        cfg = project(toml)
        for name, body in files.items():
            (cfg.root / name).parent.mkdir(parents=True, exist_ok=True)
            (cfg.root / name).write_text(body)
        return cfg

    def check(self, files):
        cfg = self.project(files)
        rc, out = run(cfg)
        log = cfg.root / "reports" / "check" / "test.log"
        return rc, out, log.read_text() if log.is_file() else ""

    def tool(self, files, *args, **env):
        cfg = self.project(files)
        return subprocess.run(
            ["sh", str(HELPER), "test", *args],
            cwd=cfg.root,
            env={**os.environ, **env},
            capture_output=True,
            text=True,
        )

    def assert_line(self, out, verdict):
        self.assertRegex(out.splitlines()[-1], rf"^{verdict} \(\d+s\)$", out)


class DeclaredTest(Project):
    def command(self, files):
        done = self.tool(files, PYTHON_TOOL_DRY="1")
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_every_declaring_place_selects_pytest(self):
        name = '[project]\nname = "demo"\n'
        cases = {
            "dev extra": {
                "pyproject.toml": name + '[project.optional-dependencies]\ndev = ["pytest"]\n'
            },
            "dev group": {"pyproject.toml": GROUP},
            "included group": {
                "pyproject.toml": name + '[dependency-groups]\ntests = ["PyTest[x] ~= 8.0"]\n'
                'dev = [{include-group = "tests"}]\n'
            },
            "own extra": {
                "pyproject.toml": name + '[project.optional-dependencies]\ntests = ["pytest"]\n'
                'dev = ["demo[tests]"]\n'
            },
            "legacy uv key": {
                "pyproject.toml": name + '[tool.uv]\ndev-dependencies = ["pytest==8.3.0"]\n'
            },
            "requirements-dev.txt": {"requirements-dev.txt": "ruff\npytest>=8  # tests\n"},
            "included requirements": {
                "requirements-dev.txt": "-r requirements/test.txt\n",
                "requirements/test.txt": "pytest ; python_version >= '3.11'\n",
            },
            "unreadable pyproject": {"pyproject.toml": '[project\ndev = ["pytest"]\n'},
        }
        for place, files in cases.items():
            with self.subTest(place):
                self.assertIn("-m pytest", self.command(files))

    def test_a_mention_that_declares_nothing_keeps_unittest(self):
        name = '[project]\nname = "demo"\ndescription = "not pytest"  # "pytest"\n'
        cases = {
            "comment": {"pyproject.toml": name},
            "plugin only": {"pyproject.toml": name + '[dependency-groups]\ndev = ["pytest-cov"]\n'},
            "other group": {"pyproject.toml": name + '[dependency-groups]\ndocs = ["pytest"]\n'},
            "runtime only": {"pyproject.toml": name + 'dependencies = ["pytest"]\n'},
            "requirements": {"requirements-dev.txt": "# pytest\npytest-cov\n"},
        }
        for place, files in cases.items():
            with self.subTest(place):
                out = self.command(files)
                self.assertIn("unittest", out)
                self.assertNotIn("-m pytest", out)

    def test_missing_pytest_fails_and_names_setup(self):
        rc, out, log = self.check({"pyproject.toml": GROUP, "test_ok.py": PASSING})
        self.assertNotEqual(rc, 0, out)
        self.assertIn(NOT_INSTALLED, log)
        self.assertNotIn("Ran 1 test", log)

    def test_missing_pytest_names_setup_under_a_time_budget_too(self):
        done = self.tool({"pyproject.toml": GROUP}, RAVDO_TEST_TIMES=str(self.base / "times"))
        self.assertNotEqual(done.returncode, 0)
        self.assertIn(NOT_INSTALLED, done.stderr)

    def test_the_message_says_where_setup_looks_when_a_requirements_file_lacks_pytest(self):
        done = self.tool({"pyproject.toml": GROUP, "requirements-dev.txt": "ruff\n"})
        self.assertNotEqual(done.returncode, 0)
        self.assertIn(NOT_INSTALLED, done.stderr)
        self.assertIn("installs only requirements-dev.txt", done.stderr)

    def test_a_failing_pytest_run_does_not_blame_setup(self):
        self.stub_pytest(exit_status=1)
        rc, out, log = self.check({"pyproject.toml": GROUP})
        self.assertNotEqual(rc, 0, out)
        self.assertIn("stub pytest ran", log)
        self.assertNotIn(NOT_INSTALLED, log)

    def test_pytest_with_no_tests_is_named(self):
        self.stub_pytest(exit_status=5)
        rc, out, log = self.check({"pyproject.toml": GROUP})
        self.assertEqual(rc, 0, out)
        self.assert_line(out, SKIP)
        self.assertTrue(log.splitlines()[-1].startswith("ravdo-skip: no tests ran: "), log)


class UnittestRunTest(Project):
    def test_no_tests_is_named(self):
        rc, out, log = self.check({"demo.py": ""})
        self.assertEqual(rc, 0, out)
        self.assert_line(out, SKIP)
        self.assertTrue(log.splitlines()[-1].startswith("ravdo-skip: no tests ran: "), log)

    def test_no_tests_is_named_under_a_time_budget(self):
        done = self.tool({"demo.py": ""}, RAVDO_TEST_TIMES=str(self.base / "times"))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("ravdo-skip: no tests ran: ", done.stderr.splitlines()[-1])

    def test_a_passing_test_passes(self):
        rc, out, log = self.check({"test_ok.py": PASSING})
        self.assertEqual(rc, 0, out)
        self.assert_line(out, r"All checks passed\.")
        self.assertIn("Ran 1 test", log)

    def test_a_failing_setup_class_still_fails(self):
        # Some Python versions exit 5 here: no test ran.
        rc, out, log = self.check({"test_broken.py": BROKEN_SETUP})
        self.assertNotEqual(rc, 0, out)
        self.assertNotIn("ravdo-skip", log)
        self.assertIn("synthetic", log)

    def test_only_skipped_tests_pass(self):
        rc, out, _ = self.check({"test_skipped.py": SKIPPED})
        self.assertEqual(rc, 0, out)
        self.assert_line(out, r"All checks passed\.")

    def test_arguments_reach_unittest(self):
        done = self.tool({"checks_ok.py": PASSING}, "-p", "checks_*.py", "-v")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Ran 1 test", done.stderr)


@unittest.skipUnless(shutil.which("python3.11"), "python3.11 is not available")
class Python311RunTest(UnittestRunTest):
    """The supported floor, where unittest itself exits 0 with no tests."""

    interpreter = shutil.which("python3.11")


@unittest.skipUnless(importlib.util.find_spec("pytest"), "pytest is not installed")
class RealPytestTest(Project):
    flags = ""

    def setUp(self):
        super().setUp()
        found = importlib.util.find_spec("pytest").origin
        os.environ["PYTHONPATH"] = os.path.dirname(os.path.dirname(found))

    def test_a_failing_function_is_named(self):
        files = {
            "pyproject.toml": GROUP,
            "test_ok.py": PASSING,
            "test_demo.py": "def test_synthetic_failure():\n    assert False\n",
        }
        rc, out, log = self.check(files)
        self.assertNotEqual(rc, 0, out)
        self.assertIn("test_synthetic_failure", log)

    def test_no_tests_is_named(self):
        rc, out, _ = self.check({"pyproject.toml": GROUP})
        self.assertEqual(rc, 0, out)
        self.assert_line(out, SKIP)


if __name__ == "__main__":
    unittest.main()
