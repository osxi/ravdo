"""A release heading edit that union merge keeps silently fails the `changelog` job (RV-188)."""

import subprocess
import unittest

import support
from ravdo import check, config
from test_changelog_merge import CHANGELOG, ENTRY_A, SEED, must

SCRIPT = "framework/lib/ravdo/changelog_check.py"


class ChangelogJobCase(unittest.TestCase):
    def setUp(self):
        self.root = support.mkdtemp()
        self.log = self.root / CHANGELOG
        (self.root / SCRIPT).parent.mkdir(parents=True)

    def run_job(self) -> subprocess.CompletedProcess:
        """Run the command this repo's ravdo.toml gives the job, inside the scratch project."""
        command = check.command_for(config.load(support.REPO), "changelog", False)
        self.assertTrue(command, "ravdo.toml has no changelog check job")
        if (support.REPO / SCRIPT).is_file():
            (self.root / SCRIPT).write_bytes((support.REPO / SCRIPT).read_bytes())
        return subprocess.run(command, shell=True, cwd=self.root, capture_output=True, text=True)

    def judge(self, text: str) -> subprocess.CompletedProcess:
        self.log.write_text(text, encoding="utf-8")
        return self.run_job()


class HeadingRuleTest(ChangelogJobCase):
    def assert_fails(self, text: str, *parts: str) -> None:
        proc = self.judge(text)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        for part in parts:
            self.assertIn(part, proc.stdout)

    def assert_passes(self, text: str) -> None:
        proc = self.judge(text)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_one_unreleased_heading_passes(self):
        self.assert_passes(SEED)

    def test_a_released_changelog_without_unreleased_passes(self):
        self.assert_passes(SEED.replace("## Unreleased", "## 0.2.0"))

    def test_the_real_changelog_passes(self):
        self.assert_passes((support.REPO / CHANGELOG).read_text(encoding="utf-8"))

    def test_two_unreleased_headings_fail_and_name_both_lines(self):
        text = SEED + "\n## Unreleased\n- Late entry.\n"
        self.assert_fails(text, "2 '## Unreleased' headings (lines 3, 9)")

    def test_variant_spellings_count_as_unreleased(self):
        for variant in ("## [Unreleased]", "## unreleased (frozen)", "##  [Unreleased](#next)"):
            with self.subTest(variant):
                text = SEED.replace("## 0.1.0", f"{variant}\n- x\n\n## 0.1.0")
                self.assert_fails(text, "2 '## Unreleased' headings (lines 3, 6)")

    def test_an_entry_or_subheading_that_mentions_the_heading_does_not_count(self):
        self.assert_passes(
            SEED.replace(
                "- Existing entry.\n",
                "- Existing entry about\n  ## Unreleased.\n\n### Unreleased notes\n",
            )
        )

    def test_unreleased_below_another_section_fails(self):
        text = "# Changelog\n\n## 0.2.0\n- Released.\n\n## Unreleased\n- New.\n"
        self.assert_fails(text, ":6:", "must be the first '## ' section")

    def test_a_section_heading_without_a_blank_line_above_fails(self):
        text = SEED.replace("\n## 0.1.0", "## 0.1.0")
        self.assert_fails(text, ":5:", "no blank line above")

    def test_crlf_and_a_byte_order_mark_are_read_normally(self):
        self.log.write_bytes(b"\xef\xbb\xbf" + SEED.replace("\n", "\r\n").encode())
        proc = self.run_job()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.log.write_bytes(
            b"\xef\xbb\xbf## Unreleased\r\n- a\r\n\r\n## Unreleased\r\n- b\r\n",
        )
        proc = self.run_job()
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("(lines 1, 4)", proc.stdout)

    def test_a_missing_changelog_fails_instead_of_passing_silently(self):
        proc = self.run_job()
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn(f"cannot read {CHANGELOG}", proc.stdout)


class ReleaseMergeTest(ChangelogJobCase):
    """Real union merges of a release branch and a slice branch, in both merge orders."""

    RELEASES = {
        "rename": SEED.replace("## Unreleased", "## 0.2.0"),
        "rename with date and summary": SEED.replace(
            "## Unreleased\n", "## 0.2.0 - 2026-11-26\nSummary.\n"
        ),
        "rename with a summary paragraph": SEED.replace(
            "## Unreleased\n", "## 0.2.0\n\nSummary.\n\n"
        ),
        "same-line suffix": SEED.replace("## Unreleased", "## Unreleased (0.2.0)"),
    }
    ORDERS = (("release", "slice"), ("slice", "release"))

    def merged(self, release: str, order: tuple[str, str]) -> str:
        self.root = support.mkdtemp()
        self.log = self.root / CHANGELOG
        (self.root / SCRIPT).parent.mkdir(parents=True)
        must(self.root, "init", "-q", "-b", "main")
        (self.root / ".gitattributes").write_bytes((support.REPO / ".gitattributes").read_bytes())
        self.log.write_text(SEED)
        must(self.root, "add", ".gitattributes", CHANGELOG)
        must(self.root, "commit", "-q", "-m", "seed")
        slice_text = SEED.replace("## Unreleased\n", "## Unreleased\n" + ENTRY_A)
        for name, text in (("release", release), ("slice", slice_text)):
            must(self.root, "checkout", "-q", "-b", name, "main")
            self.log.write_text(text)
            must(self.root, "commit", "-q", "-am", name)
        must(self.root, "checkout", "-q", "main")
        for name in order:
            must(self.root, "merge", "-q", "--no-ff", "--no-edit", name)
        return self.log.read_text()

    def test_the_merge_is_silent_and_the_job_fails(self):
        for label, release in self.RELEASES.items():
            for order in self.ORDERS:
                with self.subTest(release=label, order=order):
                    text = self.merged(release, order)  # raises if the merge conflicts
                    self.assertIn(ENTRY_A, text)
                    self.assertIn("## Unreleased", text)
                    proc = self.run_job()
                    self.assertEqual(proc.returncode, 1, text + proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
