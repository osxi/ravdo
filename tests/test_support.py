"""tests/support.py: what every test module gets from it."""

import os
import shutil
import subprocess
import sys
import unittest

import support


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


if __name__ == "__main__":
    unittest.main()
