"""The grep options `worker approve` reads, probed against ugrep (what a Claude Code shell runs as
`grep`). Skipped when no ugrep is installed; set RAVDO_UGREP to a path to choose one."""

import os
import shutil
import subprocess
import unittest

import support
from ravdo import approvals

UGREP = os.environ.get("RAVDO_UGREP") or shutil.which("ugrep")
# What the Claude Code `grep` function puts before the arguments (no config file is read).
PREFIX = ["-G", "--ignore-files", "--hidden", "-I", "--encoding=UTF-8"]
# The function sends any `-Z` or `-z` option (also in a cluster) to GNU grep, not to ugrep.
GNU_ONLY = set("Zz")
QUIET = {"s", "q", "no-messages", "quiet", "silent"}  # these hide the missing-file error


@unittest.skipUnless(UGREP, "ugrep is not installed")
class UgrepReadsTheSameWords(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = support.mkdtemp()
        (cls.dir / "a.txt").write_text("foo\nbaz\n", encoding="utf-8")

    def run_ugrep(self, *args):
        return subprocess.run(
            [UGREP, *PREFIX, *args],
            cwd=self.dir,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=20,
        )

    def takes_no_word(self, option):
        """True when `option` leaves `foo` as the pattern and `a.txt` as a file."""
        if option.lstrip("-") in QUIET:
            return self.run_ugrep(option, "foo", "a.txt").returncode == 0
        # a file that is not there is reported only when `foo` was not taken as an option value
        return "gone.txt" in self.run_ugrep(option, "foo", "gone.txt").stderr

    def test_each_short_flag_takes_no_word(self):
        letters = approvals.GREP_SHORT.pattern.split("[", 1)[1].split("]", 1)[0]
        self.assertIn("E", letters)  # the pattern still has the shape this test reads
        for letter in letters:
            if letter not in GNU_ONLY:
                with self.subTest(option=f"-{letter}"):
                    self.assertTrue(self.takes_no_word(f"-{letter}"))

    def test_each_long_flag_takes_no_word(self):
        for flag in sorted(approvals.GREP_FLAGS):
            with self.subTest(option=flag):
                self.assertTrue(self.takes_no_word(flag))

    def test_valued_options_take_exactly_one_word(self):
        for option in ("-A", "-B", "-C", "-m", "-e", "--regexp"):
            value = "foo" if option in ("-e", "--regexp") else "1"
            with self.subTest(option=option):
                run = self.run_ugrep(option, value, "foo", "gone.txt")
                self.assertIn("gone.txt", run.stderr)  # `foo` is still the pattern
        for option in ("-A1", "-B1", "-C1", "-m1", "-efoo", "--regexp=foo", "--max-count=1"):
            with self.subTest(option=option):
                pattern = [] if option in ("-efoo", "--regexp=foo") else ["foo"]
                self.assertIn("gone.txt", self.run_ugrep(option, *pattern, "gone.txt").stderr)
        for option in ("--color=never", "--include=*.txt", "--exclude=*.x", "--exclude-dir=d"):
            with self.subTest(option=option):
                self.assertIn("gone.txt", self.run_ugrep(option, "foo", "gone.txt").stderr)

    def test_a_word_the_policy_does_not_know_is_not_a_known_option(self):
        # ugrep rejects the abbreviations GNU grep accepts; the policy escalates both anyway
        for word in ("--col", "--coun", "--exclude-d=d"):
            with self.subTest(word=word):
                self.assertNotIn(word, approvals.GREP_FLAGS)
                self.assertEqual(self.run_ugrep(word, "foo", "a.txt").returncode, 2)


if __name__ == "__main__":
    unittest.main()
