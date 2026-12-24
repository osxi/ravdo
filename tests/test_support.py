"""tests/support.py: what every test module gets from it."""

import os
import subprocess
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


if __name__ == "__main__":
    unittest.main()
