"""tests/support.py: what every test module gets from it."""

import os
import shutil
import subprocess
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import support
from ravdo import adapter_conformance


class GitMaintenanceTest(unittest.TestCase):
    def test_a_commit_starts_no_background_maintenance(self):
        """Its lock file broke a copy of a template repository on macOS."""
        repo = support.mkdtemp()
        who = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        done = subprocess.run(
            ["git", "-C", str(repo), *who, "commit", "-q", "--allow-empty", "-m", "x"],
            env={**os.environ, "GIT_TRACE": "1"},
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("built-in: git commit", done.stderr)
        self.assertNotIn("maintenance run", done.stderr)


class PrecompileTest(unittest.TestCase):
    def test_a_copy_uses_the_bytecode_and_a_changed_file_its_own_source(self):
        framework = support.mkdtemp() / "framework"
        skip = shutil.ignore_patterns("__pycache__")
        shutil.copytree(support.REPO / "framework", framework, ignore=skip)
        (framework / "lib/ravdo/lock.py").write_text("raise SystemExit('edited before')\n")
        support.precompile(framework)

        def load(name):
            return subprocess.run(
                [sys.executable, "-v", "-c", f"import ravdo.{name} as m; print(m.__file__)"],
                env={**os.environ, "PYTHONPATH": str(framework / "lib")},
                capture_output=True,
                text=True,
            )

        done = load("versions")
        self.assertEqual(done.stdout.strip(), str(framework / "lib/ravdo/versions.py"))
        self.assertIn(f"code object from '{framework}/lib/ravdo/__pycache__/versions", done.stderr)
        self.assertIn("edited before", load("lock").stderr)
        path = framework / "lib/ravdo/versions.py"
        path.write_text(path.read_text().replace("def parse", "def parsE"))  # the same size
        code = "import ravdo.versions as m; print(hasattr(m, 'parsE'))"
        done = subprocess.run(
            [sys.executable, "-c", code],
            env={**os.environ, "PYTHONPATH": str(framework / "lib")},
            capture_output=True,
            text=True,
        )
        self.assertEqual(done.stdout.strip(), "True", done.stderr)


class OnlyCheckTest(unittest.TestCase):
    def ran(self) -> list[str]:
        suite = adapter_conformance.Suite(None)
        for name in ("create", "get", "claim"):
            suite.check(name, lambda: None)
        return [name for name, _ok, _detail in suite.results]

    def test_the_named_checks_run_in_the_order_of_the_suite(self):
        with support.only_check("claim", "create"):
            self.assertEqual(self.ran(), ["create", "claim"])
        self.assertEqual(self.ran(), ["create", "get", "claim"])

    def test_a_name_that_no_check_has_fails_and_the_real_names_are_told(self):
        with self.assertRaisesRegex(AssertionError, "no check named 'clam'.*'create', 'get'"):
            with support.only_check("create", "clam"):
                self.ran()

    def test_no_name_at_all_is_refused(self):
        with self.assertRaisesRegex(AssertionError, "name a check"):
            with support.only_check():
                self.ran()

    def test_a_failure_inside_is_not_hidden_by_a_wrong_name(self):
        with self.assertRaisesRegex(ValueError, "the real reason"):
            with support.only_check("clam"):
                raise ValueError("the real reason")


class ProcessEndsHereTest(unittest.TestCase):
    def setUp(self):
        self.place = support.mkdtemp() / "place"
        self.place.mkdir()
        self.log = self.place / "log"
        self.log.write_text("start\n")

    def add(self, line: str) -> None:
        self.log.write_text(self.log.read_text() + line + "\n")

    def second_run(self) -> None:
        self.assertEqual(self.log.read_text(), "start\n")
        self.add("second run")

    def test_the_run_goes_on_with_the_files_it_had(self):
        support.process_ends_here(self.place, self.second_run)
        self.assertEqual(self.log.read_text(), "start\n")
        self.assertEqual(list(self.place.parent.iterdir()), [self.place])

    def test_the_second_run_finds_no_cleanup_of_the_stopped_one(self):
        try:
            support.process_ends_here(self.place, self.second_run)
        finally:
            self.add("cleaned up")
        self.assertEqual(self.log.read_text(), "start\ncleaned up\n")

    def test_a_failed_second_run_fails_here_with_its_reason(self):
        with self.assertRaisesRegex(AssertionError, "nothing was repaired"):
            support.process_ends_here(self.place, lambda: self.fail("nothing was repaired"))
        self.assertEqual(self.log.read_text(), "start\n")

    def test_a_second_run_that_dies_without_a_word_fails_too(self):
        with self.assertRaisesRegex(AssertionError, "exit code 3"):
            support.process_ends_here(self.place, lambda: os._exit(3))

    def test_the_coverage_of_the_second_run_is_kept(self):
        saved = self.place.parent / "saved"
        running = SimpleNamespace(stop=lambda: None, save=lambda: saved.write_text("x"))
        coverage = SimpleNamespace(Coverage=SimpleNamespace(current=lambda: running))
        with patch.dict(sys.modules, coverage=coverage):
            support.process_ends_here(self.place, self.second_run)
        self.assertTrue(saved.exists())


class StopsTest(unittest.TestCase):
    def setUp(self):
        self.place = support.mkdtemp() / "place"
        self.place.mkdir()

    def test_only_the_chosen_steps_are_stopped_and_all_are_seen(self):
        stops = support.Stops(self, self.place, lambda: None, lambda number: number % 2)
        for step in ("a", "b", "c", "d"):
            stops(step)
        self.assertEqual(stops.seen, ["a", "b", "c", "d"])
        self.assertEqual(stops.stopped, ["b", "d"])

    def test_the_second_run_is_not_stopped_again(self):
        stops = support.Stops(self, self.place, lambda: stops("a"))
        stops("a")
        self.assertEqual(stops.stopped, ["a"])

    def test_every_failure_names_its_step(self):
        class Failing(unittest.TestCase):
            def runTest(case):
                stops = support.Stops(case, self.place, lambda: case.fail("not completed"))
                stops("fetch")
                stops("push")

        result = unittest.TestResult()
        Failing().run(result)
        names = [str(test) for test, _why in result.failures]
        self.assertEqual(len(names), 2)
        self.assertIn("0 fetch", names[0])
        self.assertIn("1 push", names[1])


if __name__ == "__main__":
    unittest.main()
