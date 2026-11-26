"""Parallel slices that each add an Unreleased CHANGELOG entry merge without a conflict (RV-180)."""

import os
import subprocess
import unittest
from pathlib import Path

import support

REPO = support.REPO
CHANGELOG = "framework/CHANGELOG.md"

SEED = """# Changelog

## Unreleased
- Existing entry.

## 0.1.0
- Older release.
"""

ENTRY_A = "- Workers: first slice entry.\n  Second line of the first entry.\n"
ENTRY_B = "- Presets: second slice entry.\n  Second line of the second entry.\n"


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    return subprocess.run(
        [
            "git",
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.invalid",  # privacy-ok
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        cwd=cwd,
        capture_output=True,
        text=True,
        env=env,
    )


def must(cwd: Path, *args: str) -> str:
    proc = git(cwd, *args)
    if proc.returncode:
        raise AssertionError(f"git {' '.join(args)} failed:\n{proc.stdout}{proc.stderr}")
    return proc.stdout


class ChangelogUnionMergeTest(unittest.TestCase):
    def setUp(self):
        self.root = support.mkdtemp()
        must(self.root, "init", "-q", "-b", "main")
        # The repo's real rule is copied, not re-written inline, so the test checks what ships.
        if (REPO / ".gitattributes").is_file():
            (self.root / ".gitattributes").write_bytes((REPO / ".gitattributes").read_bytes())
        (self.root / "framework").mkdir()
        self.log = self.root / CHANGELOG
        self.log.write_text(SEED)
        must(self.root, "add", "-A")
        must(self.root, "commit", "-q", "-m", "seed")

    def branch_with_entry(self, name: str, entry: str) -> None:
        must(self.root, "checkout", "-q", "-b", name, "main")
        text = self.log.read_text().replace("## Unreleased\n", "## Unreleased\n" + entry, 1)
        self.log.write_text(text)
        must(self.root, "commit", "-q", "-am", f"{name}: entry")
        must(self.root, "checkout", "-q", "main")

    def test_two_unreleased_entries_merge_cleanly_and_keep_both(self):
        self.branch_with_entry("slice-a", ENTRY_A)
        self.branch_with_entry("slice-b", ENTRY_B)

        must(self.root, "merge", "--no-ff", "--no-edit", "slice-a")
        proc = git(self.root, "merge", "--no-ff", "--no-edit", "slice-b")

        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        merged = self.log.read_text()
        self.assertIn(ENTRY_A, merged)
        self.assertIn(ENTRY_B, merged)
        self.assertEqual(merged.count("## Unreleased"), 1)
        self.assertEqual(must(self.root, "diff", "--name-only", "--diff-filter=U"), "")

    def test_repo_rule_is_union_for_the_real_changelog(self):
        out = must(REPO, "check-attr", "merge", CHANGELOG).strip()
        self.assertEqual(out, f"{CHANGELOG}: merge: union")


if __name__ == "__main__":
    unittest.main()
