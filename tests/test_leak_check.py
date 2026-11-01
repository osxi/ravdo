"""Synthetic leak fixtures never require a real source-project identifier."""

import contextlib
import io
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import support  # noqa: F401
from ravdo import check, leak_check
from test_check import project


class LeakCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Synthetic")
        self.git("config", "user.email", "test@example.com")
        (self.root / ".gitignore").write_text("*.local.*\n")
        (self.root / "clean.txt").write_text("clean\n")
        self.git("add", ".")
        self.git("commit", "-qm", "Initial")

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.root, capture_output=True, text=True, check=True
        ).stdout

    def patterns(self, text="(?i)synthetic-orbit\n"):
        (self.root / leak_check.PATTERNS_FILE).write_text(text)

    def scan(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rc = leak_check.main(self.root)
        return rc, out.getvalue()

    def test_absent_patterns_skip(self):
        rc, out = self.scan()
        self.assertEqual(rc, 0)
        self.assertIn("skipped", out)

    def test_clean_repo_and_ignored_patterns(self):
        self.patterns()
        self.assertEqual(self.git("ls-files", leak_check.PATTERNS_FILE), "")
        self.assertEqual(self.scan()[0], 0)

    def test_seeded_tracked_content_fails_without_echoing_the_match(self):
        self.patterns()
        (self.root / "clean.txt").write_text("SYNTHETIC-ORBIT\n")
        rc, out = self.scan()
        self.assertEqual(rc, 1)
        self.assertNotIn("SYNTHETIC-ORBIT", out)

    def test_tracked_path_is_checked(self):
        self.patterns()
        (self.root / "synthetic-orbit.txt").write_text("clean")
        self.git("add", ".")
        self.assertEqual(self.scan()[0], 1)

    def test_staged_leak_cannot_be_hidden_by_a_clean_working_copy(self):
        self.patterns()
        (self.root / "clean.txt").write_text("synthetic-orbit")
        self.git("add", "clean.txt")
        (self.root / "clean.txt").write_text("clean")
        self.assertEqual(self.scan()[0], 1)

    def test_invalid_pattern_encoding_fails_cleanly(self):
        (self.root / leak_check.PATTERNS_FILE).write_bytes(b"\xff")
        self.assertEqual(self.scan()[0], 1)

    def test_untracked_content_is_outside_the_scan(self):
        self.patterns()
        (self.root / "scratch.txt").write_text("synthetic-orbit")
        self.assertEqual(self.scan()[0], 0)

    def test_deleted_historical_content_on_another_branch_fails(self):
        self.patterns()
        self.git("checkout", "-qb", "side")
        (self.root / "clean.txt").write_text("synthetic-orbit")
        self.git("commit", "-qam", "Seed")
        self.git("checkout", "-")
        self.assertEqual(self.scan()[0], 1)

    def test_commit_message_is_checked(self):
        self.patterns()
        self.git("commit", "--allow-empty", "-qm", "synthetic-orbit")
        self.assertEqual(self.scan()[0], 1)

    def test_old_path_is_checked(self):
        self.patterns()
        self.git("mv", "clean.txt", "synthetic-orbit.txt")
        self.git("commit", "-qm", "Rename")
        self.git("mv", "synthetic-orbit.txt", "clean.txt")
        self.git("commit", "-qm", "Restore")
        self.assertEqual(self.scan()[0], 1)

    def test_empty_invalid_or_tracked_patterns_fail_closed(self):
        for text in ("\n", "[\n"):
            with self.subTest(text=text):
                self.patterns(text)
                self.assertEqual(self.scan()[0], 1)
        self.patterns()
        self.git("add", "-f", leak_check.PATTERNS_FILE)
        self.assertEqual(self.scan()[0], 1)

    def test_patterns_must_be_ignored(self):
        self.patterns()
        (self.root / ".gitignore").write_text("")
        self.assertEqual(self.scan()[0], 1)

    def test_patterns_previously_committed_are_rejected_even_when_absent(self):
        self.patterns()
        self.git("add", "-f", leak_check.PATTERNS_FILE)
        self.git("commit", "-qm", "Unsafe fixture")
        self.git("rm", leak_check.PATTERNS_FILE)
        self.git("commit", "-qm", "Remove fixture")
        self.assertEqual(self.scan()[0], 1)

    def test_check_job_skips_then_fails_on_a_seeded_leak(self):
        cfg = project(
            '[commands]\nlint = "true"\ntest = "true"\n[check.extra]\nleak = "python3 leak.py"\n'
        )
        self.addCleanup(shutil.rmtree, cfg.root)
        (cfg.root / "leak.py").write_text(Path(leak_check.__file__).read_text())
        (cfg.root / ".gitignore").write_text("*.local.*\nreports/\n")
        subprocess.run(["git", "add", "."], cwd=cfg.root, check=True)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(check.run(cfg, jobs=1), 0)
        self.assertIn("All checks passed.", out.getvalue())
        self.assertIn("skipped", (cfg.root / "reports/check/leak.log").read_text())
        (cfg.root / leak_check.PATTERNS_FILE).write_text("synthetic-orbit\n")
        (cfg.root / "seed.txt").write_text("synthetic-orbit\n")
        subprocess.run(["git", "add", "seed.txt"], cwd=cfg.root, check=True)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(check.run(cfg, jobs=1), 1)
        self.assertIn("FAILED: leak", out.getvalue())


if __name__ == "__main__":
    unittest.main()
