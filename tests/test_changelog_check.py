"""A release heading edit that union merge keeps silently fails the `changelog` job (RV-188),
and the `changelog` step of `check` in a project that gets the union rule (RV-211)."""

import contextlib
import io
import json
import os
import shutil
import subprocess
import unittest
from types import SimpleNamespace
from unittest import mock

import support
from ravdo import changelog_accept, changelog_check, check, config
from test_changelog_merge import CHANGELOG, ENTRY_A, SEED, must
from test_install import InstallTestCase, Sandbox

SCRIPT = "framework/lib/ravdo/changelog_check.py"
RECORD = ".ravdo-changelog.json"


class ChangelogJobCase(unittest.TestCase):
    """The `changelog` job and `changelog accept`, run in this process (RV-337).

    A release tag is a text in `self.tags`, standing in for what `changelog_check.tagged()` reads
    from git: TaggedFileTest covers that function against a real repository, and GitJobCase runs
    the job as a subprocess in real repositories.
    """

    def setUp(self):
        patcher = mock.patch.object(changelog_check, "tagged", lambda file, tag: self.tags.get(tag))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.new_root()

    def new_root(self) -> None:
        self.root = support.mkdtemp()
        self.log = self.root / CHANGELOG
        self.log.parent.mkdir(parents=True)
        self.tags: dict[str, str] = {}
        self.released = ""  # the file as the latest release commit holds it

    def run_job(self, path: str = CHANGELOG, cwd=None) -> SimpleNamespace:
        """`changelog_check.py <path>` as the job runs it, from the project root."""
        out, err = io.StringIO(), io.StringIO()
        with (
            contextlib.chdir(cwd or self.root),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            rc = changelog_check.main([path])
        return SimpleNamespace(returncode=rc, stdout=out.getvalue(), stderr=err.getvalue())

    def judge(self, text: str):
        self.log.write_text(text, encoding="utf-8")
        return self.run_job()

    def release(self, text: str, *tags: str) -> None:
        """The changelog released as `text` and tagged `tags`."""
        self.log.write_text(text, encoding="utf-8")
        self.released = text
        self.tag(*tags)

    def tag(self, *names: str) -> None:
        """Tag the latest release commit."""
        for name in names:
            self.tags[name] = self.released

    def untag(self, *names: str) -> None:
        for name in names:
            del self.tags[name]

    def ravdo(self, *args: str) -> SimpleNamespace:
        """`ravdo changelog <args>`: what the dispatcher hands to changelog_accept."""
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = changelog_accept.main(config.load(self.root), list(args))
        return SimpleNamespace(returncode=rc, stdout=out.getvalue(), stderr=err.getvalue())

    def assert_job(self, text: str, returncode: int, *parts: str) -> str:
        proc = self.judge(text)
        self.assertEqual(proc.returncode, returncode, proc.stdout + proc.stderr)
        for part in parts:
            self.assertIn(part, proc.stdout)
        return proc.stdout


class GitJobCase(ChangelogJobCase):
    """The job as this repo's ravdo.toml runs it, in real git repositories."""

    def setUp(self):
        self.new_root()

    def new_root(self) -> None:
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

    def branches(self, release: str, slice_text: str) -> None:
        """A new repo with the shipped merge rule: SEED on main, then one commit on each of the
        branches `release` and `slice`; main stays checked out."""
        self.new_root()
        must(self.root, "init", "-q", "-b", "main")
        (self.root / ".gitattributes").write_bytes((support.REPO / ".gitattributes").read_bytes())
        self.log.write_text(SEED)
        must(self.root, "add", ".gitattributes", CHANGELOG)
        must(self.root, "commit", "-q", "-m", "seed")
        for name, text in (("release", release), ("slice", slice_text)):
            must(self.root, "checkout", "-q", "-b", name, "main")
            self.log.write_text(text)
            must(self.root, "commit", "-q", "-am", name)
        must(self.root, "checkout", "-q", "main")

    def merge(self, name: str) -> None:
        must(self.root, "merge", "-q", "--no-ff", "--no-edit", name)  # raises on a conflict

    def release(self, text: str, *tag: str) -> None:
        must(self.root, "init", "-q", "-b", "main")
        self.log.write_text(text, encoding="utf-8")
        must(self.root, "add", CHANGELOG)
        must(self.root, "commit", "-q", "-m", "release")
        if tag:
            must(self.root, "tag", *tag)

    def tag(self, *names: str) -> None:
        must(self.root, "tag", *names)

    def untag(self, *names: str) -> None:
        must(self.root, "tag", "-d", *names)


class HeadingRuleTest(unittest.TestCase):
    """The heading rules, through `changelog_check.problems()` on the text alone (RV-337)."""

    def assert_fails(self, text: str, *parts: str) -> None:
        found = "\n".join(f":{n}: {message}" for n, message in changelog_check.problems(text))
        self.assertTrue(found, "no heading problem found")
        for part in parts:
            self.assertIn(part, found)

    def assert_passes(self, text: str) -> None:
        self.assertEqual(changelog_check.problems(text), [])

    def test_one_unreleased_heading_passes(self):
        self.assert_passes(SEED)

    def test_a_released_changelog_without_unreleased_passes(self):
        self.assert_passes(SEED.replace("## Unreleased", "## 0.2.0"))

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

    def test_a_heading_in_a_code_fence_or_html_comment_does_not_count(self):
        second = "## Unreleased\n- Example.\n"
        for label, block in (
            ("backtick fence", f"```\n{second}```"),
            ("fence with an info string", f"```markdown\n\n{second}```"),
            ("tilde fence", f"~~~\n{second}~~~~"),
            ("shorter fence inside", f"````\n```\n{second}```\n````"),
            ("other fence inside", f"~~~\n```\n{second}~~~"),
            ("closer with text does not close", f"```\n```sh\n{second}```"),
            ("indented closer", f"```\n{second}   ```"),
            ("comment", f"<!--\n{second}-->"),
            ("comment with text on its lines", f"<!-- Template:\n{second}end -->"),
            ("fence marker inside a comment", f"<!--\n```\n{second}-->"),
            ("comment marker inside a fence", f"```\n<!--\n{second}```"),
            ("after a list item fence left open", f"-  x\n\n  ```\n\nText.\n\n```sh\n{second}```"),
        ):
            with self.subTest(label):
                self.assert_passes(f"{SEED}\n{block}\n")

    def test_a_hidden_heading_above_the_unreleased_one_does_not_count(self):
        for block in ("```\n## 0.9.0\n```", "<!--\n## 0.9.0\n-->"):
            with self.subTest(block):
                self.assert_passes(
                    SEED.replace("## Unreleased", f"{block}\n\n## Unreleased"),
                )

    def test_a_heading_after_a_closed_or_unopened_block_counts(self):
        for label, block in (
            ("after a fence", "```\ncode\n```"),
            ("after a comment", "<!--\nnote\n-->"),
            ("after a one-line comment", "<!-- note -->"),
            ("after an empty comment", "<!-->"),
            ("comment marker inside a line", "- Mentions `<!--` markers."),
            ("backticks inside a line", "- Wrap it in ``` marks."),
            ("inline code at the line start", "```code``` is inline."),
            ("fence closed inside a comment", "<!--\n```\n-->"),
            ("list item fence left open", "- Item:\n\n  ```\n  code"),
            ("fence on a list marker line left open", "- ```\n  code"),
            ("list item comment left open", "- Item:\n  <!--"),
            ("fence on a list marker line", "- ```\n  code\n  ```"),
        ):
            with self.subTest(label):
                # The tail is balanced as it stands, and would also close a block wrongly taken
                # as open above, which would then hide the second heading.
                tail = "```\n```sh\n```\n\n<!--\n-->\n"
                self.assert_fails(
                    f"{SEED}\n{block}\n\n## Unreleased\n- Late.\n\n{tail}",
                    "2 '## Unreleased' headings",
                )

    def test_a_block_left_open_hides_no_heading(self):
        late = "## Unreleased\n- Late."
        for label, text in (
            ("fence", f"{SEED}\n```\n\n{late}\n"),
            ("comment", f"{SEED}\n<!--\n\n{late}\n"),
            # The stray fence pairs with the next one, so the last one is left open.
            ("stray fence before a block", f"{SEED}\n```\n\n{late}\n\n```\ncode\n```\n"),
        ):
            with self.subTest(label):
                self.assert_fails(text, "2 '## Unreleased' headings")

    def test_a_heading_right_after_a_block_still_needs_a_blank_line(self):
        for block in ("```\ncode\n```", "<!--\nnote\n-->"):
            with self.subTest(block):
                self.assert_fails(
                    SEED.replace("## 0.1.0", f"{block}\n## 0.1.0"), "no blank line above"
                )


class FileJobTest(ChangelogJobCase):
    """The job reads the file: the real changelog, line endings, and a file that is not there."""

    def test_the_real_changelog_passes(self):
        proc = self.judge((support.REPO / CHANGELOG).read_text(encoding="utf-8"))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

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


class ReleaseMergeTest(GitJobCase):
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
        self.branches(release, SEED.replace("## Unreleased\n", "## Unreleased\n" + ENTRY_A))
        for name in order:
            self.merge(name)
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


TWICE = SEED + "\n## Unreleased\n- Late entry.\n"


def section_of(text: str, line: str) -> str:
    """The '## ' heading above the first occurrence of `line`."""
    above = text.splitlines()[: text.splitlines().index(line)]
    return [h for h in above if h.startswith("## ")][-1]


@support.slow
class ReleasedSectionMergeTest(GitJobCase):
    """A release merges first, then a slice whose entry union merge puts in the released
    section while the headings stay normal (RV-212). The release tag shows the difference."""

    FRESH = SEED.replace("## Unreleased\n", "## Unreleased\n\n## 0.2.0\n")
    RENAMED = SEED.replace("## Unreleased", "## 0.2.0")
    TOP = SEED.replace("## Unreleased\n", "## Unreleased\n" + ENTRY_A)
    END = SEED.replace("- Existing entry.\n", "- Existing entry.\n" + ENTRY_A)
    CASES = (
        ("fresh heading, entry at the top", FRESH, TOP),
        ("fresh heading, entry at the end", FRESH, END),
        ("rename, entry at the end", RENAMED, END),
    )
    FIRST = ENTRY_A.splitlines()[0]

    def assert_entry_refused(self) -> None:
        text = self.log.read_text()
        self.assertEqual(section_of(text, self.FIRST), "## 0.2.0", text)
        self.assertEqual(changelog_check.problems(text), [], "the headings look normal")
        proc = self.run_job()
        self.assertEqual(proc.returncode, 1, text + proc.stdout + proc.stderr)
        line = text.splitlines().index(self.FIRST) + 1
        self.assertIn(
            f"{CHANGELOG}:{line}: 2 lines in '## 0.2.0' are not in tag v0.2.0", proc.stdout
        )
        self.assertIn(self.FIRST, proc.stdout)

    def test_a_slice_merged_after_the_tagged_release_fails(self):
        for label, release, slice_text in self.CASES:
            with self.subTest(label):
                self.branches(release, slice_text)
                self.merge("release")
                must(self.root, "tag", "v0.2.0")
                self.merge("slice")
                self.assert_entry_refused()

    def test_a_slice_rebased_onto_the_tagged_release_fails(self):
        for label, release, slice_text in self.CASES:
            with self.subTest(label):
                self.branches(release, slice_text)
                self.merge("release")
                must(self.root, "tag", "v0.2.0")
                must(self.root, "checkout", "-q", "slice")
                must(self.root, "rebase", "-q", "main")
                self.assert_entry_refused()

    def test_a_tag_on_the_release_branch_catches_a_slice_merged_before_it(self):
        self.branches(self.RENAMED, self.END)
        must(self.root, "tag", "v0.2.0", "release")
        self.merge("slice")
        self.merge("release")
        self.assert_entry_refused()

    def test_a_slice_that_is_part_of_the_tagged_release_passes(self):
        for label, release, slice_text in self.CASES:
            for order in ReleaseMergeTest.ORDERS:
                with self.subTest(label, order=order):
                    self.branches(release, slice_text)
                    for name in order:
                        self.merge(name)
                    must(self.root, "tag", "v0.2.0")
                    proc = self.run_job()
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_a_git_dir_in_the_environment_does_not_hide_the_entry(self):
        self.branches(self.RENAMED, self.END)
        self.merge("release")
        must(self.root, "tag", "v0.2.0")
        self.merge("slice")
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.root / ".git")}):
            self.assert_entry_refused()


class TaggedSectionTest(ChangelogJobCase):
    """What counts as a change to a released section, and what happens without a usable tag."""

    RELEASED = "# Changelog\n\n## 0.2.0\n- Second.\n- Third.\n\n## 0.1.0\n- First.\n"

    def test_an_unchanged_release_passes_and_says_it_compared(self):
        self.release(self.RELEASED, "v0.2.0")
        out = self.assert_job(self.RELEASED, 0, "no new lines in 1 tagged release section")
        self.assertNotIn("note:", out)

    def test_an_older_release_is_guarded_by_its_own_tag(self):
        self.release(self.RELEASED, "v0.1.0")
        self.assert_job(
            self.RELEASED + "- Late.\n", 1, ":9: 1 line in '## 0.1.0' is not in tag v0.1.0"
        )

    def test_new_entries_under_unreleased_pass(self):
        self.release(self.RELEASED, "v0.2.0")
        self.assert_job(self.RELEASED.replace("## 0.2.0", "## Unreleased\n- New.\n\n## 0.2.0"), 0)

    def test_an_annotated_tag_without_v_and_a_linked_heading_are_matched(self):
        released = self.RELEASED.replace("## 0.2.0", "## [0.2.0](#x) - 2026-01-02")
        self.release(released, "0.2.0")
        self.assert_job(released.replace("- Third.\n", "- Third.\n- Late.\n"), 1, "tag 0.2.0")

    def test_a_pre_release_and_a_v_heading_are_matched(self):
        released = self.RELEASED.replace("## 0.2.0", "## v0.2.0-rc.1")
        self.release(released, "v0.2.0-rc.1")
        self.assert_job(released.replace("- Third.\n", "- Third.\n- Late.\n"), 1, "tag v0.2.0-rc.1")

    def test_an_edited_heading_removed_lines_and_blank_lines_pass(self):
        self.release(self.RELEASED, "v0.2.0")
        text = self.RELEASED.replace("## 0.2.0\n- Second.\n", "## [0.2.0] - 2026-01-02\n\n")
        self.assert_job(text, 0)

    def test_a_reworded_released_line_fails(self):
        self.release(self.RELEASED, "v0.2.0")
        self.assert_job(self.RELEASED.replace("Third.", "3rd."), 1, "- 3rd.")

    def test_a_heading_in_a_block_does_not_end_a_released_section(self):
        for opener, closer in (("```", "```"), ("<!--", "-->")):
            with self.subTest(opener):
                self.new_root()
                block = f"{opener}\n## Unreleased\n{closer}\n"
                released = self.RELEASED.replace("- Third.\n", f"- Third.\n{block}")
                self.release(released, "v0.2.0")
                self.assert_job(released, 0, "no new lines in 1 tagged release section")
                self.assert_job(
                    released.replace(block, f"{block}- Late.\n"),
                    1,
                    ":9: 1 line in '## 0.2.0' is not in tag v0.2.0",
                )

    def test_a_line_added_inside_a_released_block_fails(self):
        released = self.RELEASED.replace("- Third.\n", "- Third.\n```\n## x\n```\n")
        self.release(released, "v0.2.0")
        self.assert_job(released.replace("## x\n", "## x\n## y\n"), 1, ":8:", "## y")

    MARKERS = (("```", "```"), ("~~~", "~~~"), ("<!--", "-->"))
    UNRELEASED = RELEASED.replace("## 0.2.0", "## Unreleased\n- New.\n\n## 0.2.0")
    HIDDEN = "'## 0.2.0' is only inside a code fence or HTML comment"

    def test_a_tagged_heading_without_a_space_fails_without_an_acceptance_record(self):
        for tag in ("v0.2.0", "0.2.0"):
            with self.subTest(tag=tag):
                self.new_root()
                self.release(self.UNRELEASED, tag)
                text = self.UNRELEASED.replace("## 0.2.0", "##0.2.0")
                self.assertFalse((self.root / RECORD).exists())
                self.assert_job(text, 1, f"{CHANGELOG}:6:", "missing space", f"tag {tag}")
                self.assert_job(self.UNRELEASED, 0, "no new lines in 1 tagged release section")

    def test_a_missing_space_without_a_tagged_heading_passes(self):
        self.release(self.UNRELEASED.replace("## 0.2.0", "## Unreleased example"), "v0.2.0")
        self.assert_job(self.UNRELEASED.replace("## 0.2.0", "##0.2.0"), 0)

    def test_a_malformed_example_of_a_visible_release_passes(self):
        self.release(self.UNRELEASED, "v0.2.0")
        text = self.UNRELEASED.replace("- New.", "- New.\n\n```\n##0.2.0\n```")
        self.assert_job(text, 0)

    def test_a_release_heading_hidden_by_stray_markers_fails(self):
        for opener, closer in self.MARKERS:
            around = f"- New.\n\n{opener}\n## 0.2.0\n{closer}\n"
            apart = f"- New.\n{opener}\n\n## 0.2.0\n- Second.\n{closer}\n"
            for label, text in (
                ("around", self.UNRELEASED.replace("- New.\n\n## 0.2.0\n", around)),
                (
                    "apart",
                    self.UNRELEASED.replace("- New.\n\n## 0.2.0\n- Second.\n", apart),
                ),
            ):
                with self.subTest(opener=opener, label=label):
                    self.new_root()
                    self.release(self.UNRELEASED, "v0.2.0")
                    line = text.splitlines().index("## 0.2.0") + 1
                    expected = f"{CHANGELOG}:{line}: {self.HIDDEN}"
                    self.assert_job(text, 1, expected, "tag v0.2.0", "stray")
                    late = text.replace("- Third.\n", "- Third.\n- Late.\n")
                    self.assert_job(late, 1, expected)

    def test_a_release_tagged_with_its_heading_already_hidden_fails(self):
        text = self.UNRELEASED.replace("- New.\n", "- New.\n```\n")
        text = text.replace("- Second.\n", "- Second.\n```\n")
        self.release(text, "0.2.0")
        self.assert_job(text, 1, f":7: {self.HIDDEN}", "tag 0.2.0")

    def test_a_hidden_release_heading_is_reported_once_in_any_heading_form(self):
        self.release(self.RELEASED, "v0.2.0")
        block = "```\n## [v0.2.0] - 2026-01-02\n## 0.2.0\n```\n"
        out = self.assert_job(self.RELEASED.replace("## 0.2.0\n", block), 1, f":4: {self.HIDDEN}")
        self.assertEqual(out.count("is only inside"), 1, out)

    def test_an_example_of_a_visible_or_untagged_version_in_a_block_passes(self):
        self.release(self.RELEASED, "v0.2.0")
        for version in ("0.2.0", "0.3.0"):
            with self.subTest(version):
                example = f"```\n## {version}\n```\n\n## 0.2.0\n"
                self.assert_job(self.RELEASED.replace("## 0.2.0\n", example), 0)

    def test_a_repeated_released_line_fails(self):
        self.release(self.RELEASED, "v0.2.0")
        self.assert_job(self.RELEASED.replace("- Third.\n", "- Third.\n- Third.\n"), 1, ":6:")

    def test_crlf_in_the_working_file_is_not_a_change(self):
        self.release(self.RELEASED, "v0.2.0")
        self.log.write_bytes(b"\xef\xbb\xbf" + self.RELEASED.replace("\n", "\r\n").encode())
        proc = self.run_job()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_the_newest_release_without_a_tag_passes_with_a_note(self):
        self.release(self.RELEASED, "v0.1.0")
        out = self.assert_job(self.RELEASED, 0, "note: no tag v0.2.0 or 0.2.0 holds '## 0.2.0'")
        self.assertEqual(out.count("note:"), 1)

    def test_a_tag_without_the_section_is_no_baseline(self):
        self.release(self.RELEASED.replace("## 0.2.0", "## Unreleased"), "v0.2.0")
        self.assert_job(self.RELEASED, 0, "note: no tag v0.2.0 or 0.2.0 holds '## 0.2.0'")

    def test_outside_a_git_repository_the_job_passes_with_the_note(self):
        self.assert_job(self.RELEASED, 0, "note: no tag v0.2.0", "headings are ok")


class ParserTest(unittest.TestCase):
    """The parser functions on text alone (RV-337)."""

    TEXT = (
        "# Changelog\n\n## Unreleased\n- New.\n\n```\n## 0.9.0\n```\n\n"
        "## [0.2.0] - 2026-01-02\n- Second.\n\n\n## 0.1.0\n- First.\n- First again.\n"
    )

    def test_headings_are_the_numbers_of_the_lines_outside_blocks(self):
        self.assertEqual(changelog_check.headings(self.TEXT.splitlines()), [3, 10, 14])

    def test_releases_map_each_version_to_its_non_blank_lines(self):
        found = changelog_check.releases(self.TEXT)
        self.assertEqual(list(found), ["0.2.0", "0.1.0"])
        self.assertEqual(found["0.2.0"], [(11, "- Second.")])
        self.assertEqual([line for _, line in found["0.1.0"]], ["- First.", "- First again."])

    def test_new_lines_count_each_released_line_once(self):
        body = [(1, "- a"), (2, "- a"), (3, "- b")]
        self.assertEqual(changelog_check.new_lines(body, ["- a", "- b"]), [(2, "- a")])
        self.assertEqual(changelog_check.new_lines(body, ["- a", "- a", "- b"]), [])

    def test_a_section_hash_ignores_numbers_and_trailing_space_and_keeps_order(self):
        one = changelog_check.section_hash([(1, "- a"), (2, "- b")])
        self.assertRegex(one, r"^sha256:[0-9a-f]{64}$")
        self.assertEqual(one, changelog_check.section_hash([(7, "- a"), (9, "- b")]))
        self.assertNotEqual(one, changelog_check.section_hash([(1, "- b"), (2, "- a")]))

    def test_a_line_names_a_version_as_a_heading_would_not_as_a_mention(self):
        lines = ["# Changelog", "", "- Fixed a fault from 0.2.0.", "##0.2.0", "## 0.2.0.1"]
        self.assertEqual(changelog_check.unread_heading(lines, "0.2.0"), 4)
        self.assertIsNone(changelog_check.unread_heading(lines[:3], "0.2.0"))


class TaggedFileTest(unittest.TestCase):
    """`changelog_check.tagged()` against a real repository: what the other tests fake."""

    def setUp(self):
        self.root = support.mkdtemp()
        (self.root / "docs").mkdir()
        self.file = self.root / "docs" / "NEWS.md"
        self.file.write_text("# Changelog\n\n## 0.2.0\n- Second.\n", encoding="utf-8")
        must(self.root, "init", "-q", "-b", "main")
        must(self.root, "add", "docs/NEWS.md")
        must(self.root, "commit", "-q", "-m", "release")
        must(self.root, "tag", "v0.2.0")
        must(self.root, "tag", "-a", "-m", "release", "0.2.0")
        self.file.write_text("# Changelog\n\n## 0.2.0\n- Second.\n- Late.\n", encoding="utf-8")

    def test_a_tag_gives_the_file_as_it_was_released(self):
        for tag in ("v0.2.0", "0.2.0"):
            with self.subTest(tag):
                self.assertEqual(
                    changelog_check.tagged(self.file, tag),
                    "# Changelog\n\n## 0.2.0\n- Second.\n",
                )

    def test_a_missing_tag_or_file_or_repository_gives_none(self):
        self.assertIsNone(changelog_check.tagged(self.file, "v9.9.9"))
        self.assertIsNone(changelog_check.tagged(self.root / "docs" / "OTHER.md", "v0.2.0"))
        outside = support.mkdtemp() / "NEWS.md"
        outside.write_text("x\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": str(outside.parent.parent)}):
            self.assertIsNone(changelog_check.tagged(outside, "v0.2.0"))

    def test_a_git_dir_in_the_environment_does_not_hide_the_tag(self):
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.root / ".git")}):
            self.assertIn("- Second.", changelog_check.tagged(self.file, "v0.2.0"))

    def test_the_section_is_compared_with_the_heading_of_its_annotated_tag(self):
        text = self.file.read_text(encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = changelog_check.report(self.root, self.file, "docs/NEWS.md", "docs/NEWS.md", None)
        self.assertEqual(rc, 1, text + out.getvalue())
        self.assertIn("1 line in '## 0.2.0' is not in tag v0.2.0", out.getvalue())


class AcceptTest(ChangelogJobCase):
    """`ravdo changelog accept <version>` records the hash of a reviewed correction (RV-228)."""

    RELEASED = "# Changelog\n\n## 0.2.0\n- Second.\n- Third.\n\n## 0.1.0\n- First.\n"
    CORRECTED = RELEASED.replace("Third.", "3rd.")
    LATE = CORRECTED.replace("- 3rd.\n", "- 3rd.\n- Late.\n")

    def new_root(self) -> None:
        super().new_root()
        self.record = self.root / RECORD
        self.configure(CHANGELOG)

    def configure(self, changelog: str) -> None:
        (self.root / "ravdo.toml").write_text(
            f'[project]\nname = "demo"\nchangelog = "{changelog}"\n', encoding="utf-8"
        )

    def accept(self, version: str = "0.2.0") -> str:
        done = self.ravdo("accept", version)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def refused(self, version: str, part: str) -> None:
        before = self.record.read_bytes() if self.record.is_file() else None
        done = self.ravdo("accept", version)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(part, done.stdout + done.stderr)
        after = self.record.read_bytes() if self.record.is_file() else None
        self.assertEqual(after, before, "a refusal wrote the record")

    def corrected(self) -> None:
        self.release(self.RELEASED, "v0.2.0")
        self.assert_job(self.CORRECTED, 1, "1 line in '## 0.2.0' is not in tag v0.2.0")

    def test_an_accepted_correction_passes_and_is_reported(self):
        self.corrected()
        out = self.accept()
        for part in ("tag v0.2.0", "removed  - Third.", "added    - 3rd.", "commit"):
            self.assertIn(part, out)
        data = json.loads(self.record.read_text(encoding="utf-8"))
        self.assertEqual(list(data), [CHANGELOG])
        self.assertRegex(data[CHANGELOG]["0.2.0"], r"^sha256:[0-9a-f]{64}$")
        self.assert_job(self.CORRECTED, 0, f"'## 0.2.0' matches the hash accepted in {RECORD}")

    def test_a_late_entry_after_the_acceptance_fails(self):
        self.corrected()
        self.accept()
        for label, text in (
            ("below", self.LATE),
            ("above", self.CORRECTED.replace("- Second.\n", "- Late.\n- Second.\n")),
            ("repeated", self.CORRECTED.replace("- 3rd.\n", "- 3rd.\n- 3rd.\n")),
        ):
            with self.subTest(label):
                self.assert_job(
                    text,
                    1,
                    "2 lines in '## 0.2.0' are not in tag v0.2.0",
                    f"'## 0.2.0' changed after it was accepted in {RECORD}",
                )

    def test_any_other_change_to_the_accepted_section_fails(self):
        self.corrected()
        self.accept()
        for label, text in (
            ("edited again", self.RELEASED.replace("Third.", "Third!")),
            ("line removed", self.CORRECTED.replace("- Second.\n", "")),
            ("lines reordered", self.CORRECTED.replace("- Second.\n- 3rd.", "- 3rd.\n- Second.")),
            ("indented", self.CORRECTED.replace("- 3rd.", "  - 3rd.")),
        ):
            with self.subTest(label):
                self.assert_job(text, 1, "changed after it was accepted")

    def test_what_the_tag_comparison_ignores_keeps_the_acceptance(self):
        self.corrected()
        self.accept()
        text = self.CORRECTED.replace("## 0.2.0\n", "## [0.2.0] - 2026-01-02\n\n")
        self.assert_job(text.replace("- 3rd.", "- 3rd.   "), 0)
        self.log.write_bytes(b"\xef\xbb\xbf" + self.CORRECTED.replace("\n", "\r\n").encode())
        proc = self.run_job()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def stale(self, version: str = "0.2.0") -> str:
        return f"'## {version}' has no line that tag v{version} lacks, but {RECORD} still accepts"

    def test_restoring_the_released_text_reports_the_old_record_entry(self):
        self.corrected()
        self.accept()
        out = self.assert_job(
            self.RELEASED, 1, self.stale(), f'delete "0.2.0" under "{CHANGELOG}"', "commit"
        )
        self.assertNotIn("A tagged release does not change", out)
        self.assertNotIn("headings are ok", out)
        self.record.write_text(f'{{"{CHANGELOG}": {{}}}}\n', encoding="utf-8")
        self.assert_job(self.RELEASED, 0, "no new lines in 1 tagged release section")
        self.assert_job(self.CORRECTED, 1, "1 line in '## 0.2.0' is not in tag v0.2.0")

    def test_an_entry_for_a_section_that_only_lost_lines_is_reported(self):
        self.corrected()
        self.accept()
        for label, text in (
            ("one line gone", self.CORRECTED.replace("- 3rd.\n", "")),
            ("all lines gone", self.CORRECTED.replace("- Second.\n- 3rd.\n", "")),
        ):
            with self.subTest(label):
                self.assert_job(text, 1, self.stale())

    def test_an_old_entry_leaves_the_other_sections_acceptance_alone(self):
        self.release(self.RELEASED, "v0.2.0")
        self.tag("v0.1.0")
        both = self.CORRECTED.replace("First.", "1st.")
        self.log.write_text(both, encoding="utf-8")
        self.accept()
        self.accept("0.1.0")
        restored = self.RELEASED.replace("First.", "1st.")
        out = self.assert_job(
            restored, 1, self.stale(), f"'## 0.1.0' matches the hash accepted in {RECORD}"
        )
        self.assertNotIn(self.stale("0.1.0"), out)

    def test_an_old_entry_waits_until_the_headings_pass(self):
        # A stray heading can cut a section short, so it only seems to match its tag.
        self.corrected()
        self.accept()
        cut = self.CORRECTED.replace("- 3rd.", "## Unreleased\n- 3rd.")
        out = self.assert_job(cut, 1, "no blank line above")
        self.assertNotIn("still accepts", out)

    def test_an_entry_for_a_section_that_cannot_be_compared_is_not_reported(self):
        self.corrected()
        self.accept()
        self.untag("v0.2.0")  # as in a clone without tags
        out = self.assert_job(self.RELEASED, 0, "headings are ok")
        self.assertNotIn("still accepts", out)

    DELETED = "# Changelog\n\n## 0.1.0\n- First.\n"

    def leftover(self, version: str = "0.2.0", path: str = CHANGELOG) -> str:
        return (
            f"{path} has no '## {version}' section, but {RECORD} still accepts a correction of "
            f'it; restore the section, or, if it was removed on purpose, delete "{version}" under '
            f'"{path}" there and commit the file'
        )

    def test_a_deleted_accepted_section_reports_its_record_entry(self):
        self.corrected()
        self.accept()
        out = self.assert_job(self.DELETED, 1, self.leftover())
        self.assertNotIn("headings are ok", out)
        self.assert_job("# Changelog\n", 1, self.leftover())
        self.record.write_text(f'{{"{CHANGELOG}": {{}}}}\n', encoding="utf-8")
        self.assert_job(self.DELETED, 0, "headings are ok")

    def test_a_leftover_entry_needs_no_tag_and_leaves_other_entries_alone(self):
        self.release(self.RELEASED, "v0.2.0")
        self.tag("v0.1.0")
        both = self.CORRECTED.replace("First.", "1st.")
        self.log.write_text(both, encoding="utf-8")
        self.accept()
        self.accept("0.1.0")
        kept = self.DELETED.replace("First.", "1st.")
        out = self.assert_job(
            kept, 1, self.leftover(), f"'## 0.1.0' matches the hash accepted in {RECORD}"
        )
        self.assertNotIn(self.leftover("0.1.0"), out)
        self.untag("v0.2.0")  # as in a clone without tags
        self.assert_job(kept, 1, self.leftover())

    def test_a_key_that_is_no_version_number_is_a_leftover_entry(self):
        self.release(self.RELEASED, "v0.2.0")
        for key in ("v0.2.0", ""):
            with self.subTest(key=key):
                self.record.write_text(json.dumps({CHANGELOG: {key: "sha256:x"}}))
                self.assert_job(self.RELEASED, 1, self.leftover(key))

    def test_a_mention_of_the_version_elsewhere_does_not_hide_a_leftover_entry(self):
        self.corrected()
        self.accept()
        for label, extra in (
            ("entry", "- Fixed a fault from 0.2.0."),
            ("entry with an issue number", "- #12 broke in 0.2.0."),
            ("link reference", "[0.2.0]: https://example.com/releases/0.2.0"),
            ("another version's heading", "\n## 0.0.9 (before 0.2.0)"),
            ("pre-release heading", "\n## 0.2.0-rc.1"),
            ("longer versions", "\n### 0.2.0.1 and 10.2.0 and 0.2.01"),
            ("pre-release subheading", "\n### 0.2.0-rc.1"),
        ):
            with self.subTest(label):
                self.assert_job(f"{self.DELETED}{extra}\n", 1, self.leftover())

    def test_a_malformed_or_hidden_heading_is_not_called_a_deleted_section(self):
        self.corrected()
        self.accept()
        for heading in (
            "##0.2.0",
            "# 0.2.0",
            "### [0.2.0] - 2026-01-02",
            " ## 0.2.0",
            "- ## 0.2.0",
            "> ## 0.2.0",
            "## Release 0.2.0",
            "## **0.2.0**",
            "## V0.2.0",
            "## 0.2.0, 2026-01-02",
            "## 0.2.0—2026-01-02",
            "## 0.2.0-2026-01-02",
            "[v0.2.0] - 2026-01-02",
            "**0.2.0**",
            "0.2.0\n-----",
            "Version 0.2.0\n===",
            "<!-- ## 0.2.0 -->",
            "## 2026-01-02 0.2.0",
            "<h2>0.2.0</h2>",
        ):
            with self.subTest(heading):
                text = self.RELEASED.replace("## 0.2.0", heading)
                out = self.assert_job(
                    text,
                    1,
                    f"{CHANGELOG}:3: this line names 0.2.0, but no heading is read as '## 0.2.0'",
                    f'{RECORD} accepts a correction of it under "{CHANGELOG}"',
                )
                self.assertNotIn("delete", out)

    def test_a_hidden_heading_of_an_accepted_section_is_not_called_deleted(self):
        self.corrected()
        self.accept()
        for opener, closer in TaggedSectionTest.MARKERS:
            text = self.RELEASED.replace("## 0.2.0", f"{opener}\n## 0.2.0\n{closer}")
            with self.subTest(opener, tag=True):
                out = self.assert_job(text, 1, f":4: {TaggedSectionTest.HIDDEN}")
                self.assertNotIn("delete", out)
                self.assertNotIn("this line names", out)  # reported once
        self.untag("v0.2.0")
        for opener, closer in TaggedSectionTest.MARKERS:
            text = self.RELEASED.replace("## 0.2.0", f"{opener}\n## 0.2.0\n{closer}")
            with self.subTest(opener, tag=False):
                out = self.assert_job(text, 1, f"{CHANGELOG}:4: this line names 0.2.0")
                self.assertNotIn("delete", out)

    def test_a_leftover_entry_waits_until_the_headings_pass(self):
        self.corrected()
        self.accept()
        for label, text in (
            ("deleted", self.DELETED.replace("\n## 0.1.0", "## 0.1.0")),
            ("malformed", self.RELEASED.replace("## 0.2.0", "##0.2.0") + "## 0.0.9\n"),
        ):
            with self.subTest(label):
                out = self.assert_job(text, 1, "no blank line above")
                self.assertNotIn("still accepts", out)
                self.assertNotIn("this line names", out)

    def test_the_acceptance_covers_only_the_named_section(self):
        self.release(self.RELEASED, "v0.2.0")
        self.tag("v0.1.0")
        both = self.CORRECTED.replace("First.", "1st.")
        self.log.write_text(both, encoding="utf-8")
        self.accept()
        out = self.assert_job(both, 1, "1 line in '## 0.1.0' is not in tag v0.1.0")
        self.assertNotIn("not in tag v0.2.0", out)
        self.accept("v0.1.0")
        self.assert_job(both, 0)
        text = self.record.read_text(encoding="utf-8")
        data = json.loads(text)
        self.assertEqual(list(data[CHANGELOG]), ["0.1.0", "0.2.0"])
        self.assertEqual(text, json.dumps(data, sort_keys=True, indent=2) + "\n")

    def test_the_acceptance_belongs_to_one_changelog_path(self):
        self.corrected()
        self.accept()
        data = json.loads(self.record.read_text(encoding="utf-8"))
        self.record.write_text(json.dumps({"OTHER.md": data[CHANGELOG]}), encoding="utf-8")
        self.assert_job(self.CORRECTED, 1, "not in tag v0.2.0")

    def test_the_path_spelling_given_to_the_script_does_not_matter(self):
        self.corrected()
        self.accept()
        for path in (f"./{CHANGELOG}", str(self.log)):
            with self.subTest(path=path):
                done = self.run_job(path)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_a_second_run_writes_nothing_and_a_new_correction_replaces_the_hash(self):
        self.corrected()
        self.accept()
        first = self.record.read_bytes()
        self.assertIn("already accepted", self.accept())
        self.assertEqual(self.record.read_bytes(), first)
        self.log.write_text(self.LATE, encoding="utf-8")
        self.accept()
        self.assertNotEqual(self.record.read_bytes(), first)
        self.assert_job(self.LATE, 0)
        self.assert_job(self.CORRECTED, 1, "changed after it was accepted")

    def test_nothing_to_accept_is_refused(self):
        self.release(self.RELEASED, "v0.2.0")
        self.refused("0.2.0", "nothing to accept")
        self.log.write_text(self.RELEASED.replace("- Third.\n", ""), encoding="utf-8")
        self.refused("0.2.0", "nothing to accept")
        self.refused("0.9.0", "no '## 0.9.0' section")
        self.refused("0.1.0.1", "no '## 0.1.0.1' section")
        self.log.write_text(self.RELEASED.replace("First.", "1st."), encoding="utf-8")
        self.untag("v0.2.0")
        self.refused("0.1.0", "no tag v0.1.0 or 0.1.0 holds '## 0.1.0'")

    def test_a_section_with_no_new_line_and_an_old_entry_says_to_delete_it(self):
        self.corrected()
        self.accept()
        advice = f'delete "0.2.0" under "{CHANGELOG}" there and commit the file'
        for label, text in (
            ("restored", self.RELEASED),
            ("line removed", self.CORRECTED.replace("- 3rd.\n", "")),
        ):
            with self.subTest(label):
                self.log.write_text(text, encoding="utf-8")
                self.refused("0.2.0", advice)
        data = json.loads(self.record.read_text(encoding="utf-8"))
        self.record.write_text(json.dumps({"OTHER.md": data[CHANGELOG]}), encoding="utf-8")
        for label, content in (
            ("another path", self.record.read_text(encoding="utf-8")),
            ("unusable record", "[]\n"),
        ):
            with self.subTest(label):
                self.record.write_text(content, encoding="utf-8")
                self.refused("0.2.0", "nothing to accept")
                self.assertNotIn("delete", self.ravdo("accept", "0.2.0").stderr)

    def test_bad_headings_are_refused(self):
        self.release(self.RELEASED, "v0.2.0")
        self.log.write_text(self.CORRECTED.replace("\n## 0.1.0", "## 0.1.0"), encoding="utf-8")
        self.refused("0.2.0", "no blank line above")

    def test_a_hidden_tagged_heading_below_the_section_is_refused(self):
        for opener, closer in (("```", "```"), ("~~~", "~~~"), ("<!--", "-->")):
            for existing in (False, True):
                with self.subTest(opener=opener, existing=existing):
                    self.new_root()
                    self.release(self.RELEASED, "v0.2.0")
                    self.tag("v0.1.0")
                    self.log.write_text(self.CORRECTED, encoding="utf-8")
                    if existing:
                        self.accept()
                    hidden = self.CORRECTED.replace("## 0.1.0\n", f"{opener}\n## 0.1.0\n{closer}\n")
                    self.log.write_text(hidden, encoding="utf-8")
                    self.refused(
                        "0.2.0",
                        f"{CHANGELOG}:8: '## 0.1.0' is only inside a code fence or HTML comment",
                    )

    def test_a_missing_or_unset_changelog_is_refused(self):
        self.refused("0.2.0", f"cannot read {CHANGELOG}")
        for value in ("", "../NEWS.md"):
            with self.subTest(value=value):
                self.configure(value)
                self.refused("0.2.0", "[project] changelog")

    def test_a_broken_record_fails_the_job_and_is_not_overwritten(self):
        self.corrected()
        for label, content in (
            ("conflict markers", "<<<<<<< ours\n{}\n"),
            ("not a table", "[]\n"),
            ("versions not a table", f'{{"{CHANGELOG}": "x"}}\n'),
            ("hash not text", f'{{"{CHANGELOG}": {{"0.2.0": 1}}}}\n'),
        ):
            with self.subTest(label):
                self.record.write_text(content, encoding="utf-8")
                self.assert_job(self.RELEASED, 1, f"cannot use {RECORD}")
                self.log.write_text(self.CORRECTED, encoding="utf-8")
                self.refused("0.2.0", f"cannot use {RECORD}")

    def test_a_record_that_is_not_a_regular_file_is_not_written(self):
        self.corrected()
        self.record.symlink_to(self.root / "elsewhere.json")
        self.refused("0.2.0", "not a regular file")
        self.assertFalse((self.root / "elsewhere.json").exists())

    def test_bad_arguments_print_the_usage(self):
        for args in ((), ("accept",), ("accept", "0.2.0", "0.1.0"), ("other", "0.2.0")):
            with self.subTest(args=args):
                done = self.ravdo(*args)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn("usage: ravdo changelog accept <version>", done.stderr)
        done = self.ravdo("--help")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("usage: ravdo changelog accept <version>", done.stdout)


class AcceptOtherFileTest(ChangelogJobCase):
    """`accept <version> --file <path>` reaches a file that `changelog_check.py <path>` guards
    besides [project] changelog (RV-242)."""

    OTHER = "docs/OTHER.md"
    RELEASED = AcceptTest.RELEASED
    CORRECTED = AcceptTest.CORRECTED

    def new_root(self) -> None:
        super().new_root()
        self.record = self.root / RECORD
        self.configure(CHANGELOG)

    def configure(self, changelog: str) -> None:
        (self.root / "ravdo.toml").write_text(
            f'[project]\nname = "demo"\nchangelog = "{changelog}"\n', encoding="utf-8"
        )

    def corrected(self, name: str = OTHER) -> None:
        """`name` released and tagged v0.2.0, then corrected, so the script fails on it."""
        other = self.root / name
        other.parent.mkdir(parents=True, exist_ok=True)
        other.write_text(self.RELEASED, encoding="utf-8")
        self.released = self.RELEASED
        self.tag("v0.2.0")
        other.write_text(self.CORRECTED, encoding="utf-8")
        self.assertIn("1 line in '## 0.2.0' is not in tag v0.2.0", self.script(1, name))

    def script(self, returncode: int, path: str = OTHER) -> str:
        done = self.run_job(path)
        self.assertEqual(done.returncode, returncode, done.stdout + done.stderr)
        return done.stdout

    def accept(self, path: str = OTHER) -> str:
        done = self.ravdo("accept", "0.2.0", "--file", path)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def accepted(self) -> dict:
        return json.loads(self.record.read_text(encoding="utf-8"))

    def test_a_correction_in_another_file_is_accepted_whatever_the_project_changelog_is(self):
        for value in (CHANGELOG, "", "../NEWS.md"):
            with self.subTest(project_changelog=value):
                self.new_root()
                self.configure(value)
                self.corrected()
                out = self.accept()
                for part in (f"in {self.OTHER} differs", "removed  - Third.", "added    - 3rd."):
                    self.assertIn(part, out)
                self.assertEqual(list(self.accepted()), [self.OTHER])
                self.assertIn(f"'## 0.2.0' matches the hash accepted in {RECORD}", self.script(0))

    def test_a_late_entry_in_the_other_file_still_fails(self):
        self.corrected()
        self.accept()
        late = self.CORRECTED.replace("- 3rd.\n", "- 3rd.\n- Late.\n")
        (self.root / self.OTHER).write_text(late, encoding="utf-8")
        self.assertIn("changed after it was accepted", self.script(1))

    def test_any_spelling_of_the_path_reaches_the_same_entry(self):
        self.corrected()
        for path in (f"./{self.OTHER}", str(self.root / self.OTHER), f"docs/../{self.OTHER}"):
            with self.subTest(path=path):
                self.record.unlink(missing_ok=True)
                self.accept(path)
                self.assertEqual(list(self.accepted()), [self.OTHER])
                self.script(0)
                self.script(0, f"./{self.OTHER}")

    def test_a_deleted_section_of_the_other_file_reports_its_entry(self):
        self.corrected()
        self.accept()
        (self.root / self.OTHER).write_text("# Changelog\n", encoding="utf-8")
        out = self.script(1, f"./{self.OTHER}")
        self.assertIn(f"./{self.OTHER} has no '## 0.2.0' section", out)
        self.assertIn(f'delete "0.2.0" under "{self.OTHER}"', out)

    def test_the_other_entries_stay(self):
        self.corrected()
        kept = {CHANGELOG: {"0.2.0": "sha256:kept"}}
        self.record.write_text(json.dumps(kept), encoding="utf-8")
        self.accept()
        data = self.accepted()
        self.assertEqual(data[CHANGELOG], kept[CHANGELOG])
        self.assertEqual(sorted(data), sorted([CHANGELOG, self.OTHER]))

    def test_the_failure_names_the_command_for_that_file(self):
        for name, shown in (
            (self.OTHER, self.OTHER),
            ("release notes/NEWS.md", "'release notes/NEWS.md'"),
        ):
            with self.subTest(name):
                self.new_root()
                self.corrected(name)
                command = f".ravdo/ravdo changelog accept <version> --file {shown}`"
                self.assertIn(command, self.script(1, f"./{name}"))

    def test_a_file_outside_the_project_gets_no_accept_command(self):
        self.corrected()
        inside = self.root / "sub"
        inside.mkdir()
        done = self.run_job(f"../{self.OTHER}", cwd=inside)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("A tagged release does not change", done.stdout)
        self.assertNotIn("changelog accept", done.stdout)

    def test_a_file_that_cannot_be_accepted_is_refused(self):
        self.corrected()
        outside = support.mkdtemp() / "NEWS.md"
        outside.write_text(self.CORRECTED, encoding="utf-8")
        for path, part in (
            ("../NEWS.md", "names no file in the project"),
            (str(outside), "names no file in the project"),
            ("", "names no file in the project"),
            (".", "names no file in the project"),
            ("docs/NONE.md", "cannot read docs/NONE.md"),
            ("docs", "cannot read docs"),
        ):
            with self.subTest(path=path):
                done = self.ravdo("accept", "0.2.0", "--file", path)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn(part, done.stderr)
                self.assertFalse(self.record.exists(), "a refusal wrote the record")

    def test_bad_file_arguments_print_the_usage(self):
        for args in (
            ("accept", "0.2.0", "--file"),
            ("accept", "--file"),
            ("accept", "--file", self.OTHER),
            ("accept", "0.2.0", self.OTHER),
            ("accept", "0.2.0", "--other", self.OTHER),
            ("accept", "0.2.0", "--file", self.OTHER, "0.1.0"),
        ):
            with self.subTest(args=args):
                done = self.ravdo(*args)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn("[--file <path>]", done.stderr)


class RepoCheckTest(unittest.TestCase):
    """`check` in this repository guards the changelog once (RV-222)."""

    def test_check_has_one_changelog_guard(self):
        cfg = config.load(support.REPO)
        names = [name for name, _ in check.quick_steps(cfg)]
        names += cfg.get("check", "jobs") + list(cfg.get("check", "extra"))
        self.assertEqual(names.count("changelog"), 1, names)


TEMPLATES: dict[tuple, Sandbox] = {}


def project_template(*flags: str):
    """A project made by `ravdo init --yes <flags>`, built once per module and copied per test."""
    if flags not in TEMPLATES:
        box = Sandbox()
        done = box.install(box.base / "fresh", "--yes", *flags)
        assert done.returncode == 0, done.stdout + done.stderr
        box.git(box.base / "fresh", "repack", "-adq")  # fewer files for each test to copy
        TEMPLATES[flags] = box
    return TEMPLATES[flags].base / "fresh"


class InstalledProjectTest(InstallTestCase):
    """`check` in a project made by `ravdo init` guards [project] changelog.

    The project is copied from a template. Most tests run the guard steps of `check` and its
    [check.extra] jobs as `check` runs them; the two marked "e2e" run `.ravdo/ravdo check`.
    """

    GUARDS = ("changelog", "acceptance record")

    def project(self, *flags):
        self.target = self.box.base / "fresh"
        shutil.copytree(project_template(*flags), self.target, symlinks=True)

    def write(self, name: str, text: str) -> None:
        (self.target / name).parent.mkdir(parents=True, exist_ok=True)
        (self.target / name).write_text(text, encoding="utf-8")

    def check(self, returncode: int) -> str:
        """The changelog steps of `check`, then its extra jobs, with `check`'s own lines."""
        cfg = config.load(self.target)
        out = io.StringIO()
        rc = 0
        with contextlib.redirect_stdout(out):
            for name, step in check.quick_steps(cfg):
                if name in self.GUARDS:
                    print(f"== {name}")
                    if step() != 0:
                        print(f"FAILED: {name}")
                        rc = 1
                        break
            extra = [] if rc else list(cfg.get("check", "extra", default={}))
            for name in extra:
                command = check.command_for(cfg, name, False)
                done = subprocess.run(
                    command, shell=True, cwd=self.target, capture_output=True, text=True
                )
                if done.returncode:
                    print(f"== {name}: exit {done.returncode}\n{done.stdout}{done.stderr}")
                    print(f"FAILED: {name}")
                    rc = 1
        self.assertEqual(rc, returncode, out.getvalue())
        return out.getvalue()

    def accept(self, *args: str) -> None:
        """`ravdo changelog accept <args>`, in this process."""
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = changelog_accept.main(config.load(self.target), ["accept", *args])
        self.assertEqual(rc, 0, out.getvalue() + err.getvalue())

    def check_e2e(self, returncode: int) -> str:
        done = self.box.ravdo(self.target, "check", "--jobs", "2")
        self.assertEqual(done.returncode, returncode, done.stdout + done.stderr)
        return done.stdout

    def test_two_unreleased_headings_in_the_default_changelog_fail_check(self):
        self.project()
        self.write("CHANGELOG.md", TWICE)
        out = self.check(1)
        self.assertIn("CHANGELOG.md:9: 2 '## Unreleased' headings (lines 3, 9)", out)
        self.assertIn("FAILED: changelog", out)
        self.write("CHANGELOG.md", SEED)
        self.assertIn("changelog check: headings are ok", self.check(0))

    def test_the_configured_changelog_is_the_one_checked(self):
        self.project("--changelog", "./release notes/NEWS.md")
        self.write("CHANGELOG.md", TWICE)  # not this project's changelog
        self.write("release notes/NEWS.md", SEED)
        self.check(0)
        self.write("release notes/NEWS.md", TWICE)
        self.assertIn("release notes/NEWS.md:9: 2 '## Unreleased' headings", self.check(1))

    def test_an_entry_added_to_a_tagged_release_fails_check(self):  # e2e
        self.project("--changelog", "./release notes/NEWS.md")
        released = SEED.replace("## Unreleased", "## 0.2.0")
        self.write("release notes/NEWS.md", released)
        self.box.git(self.target, "add", "release notes/NEWS.md")
        self.box.git(self.target, "commit", "-q", "-m", "Release")
        self.box.git(self.target, "tag", "v0.2.0")
        self.check_e2e(0)
        self.write("release notes/NEWS.md", released.replace("entry.\n", "entry.\n- Late.\n"))
        out = self.check_e2e(1)
        self.assertIn("release notes/NEWS.md:5: 1 line in '## 0.2.0' is not in tag v0.2.0", out)
        self.assertIn("FAILED: changelog", out)

    @support.slow
    def test_a_reviewed_correction_is_accepted_and_a_late_entry_still_fails(self):  # e2e
        self.project()
        released = SEED.replace("## Unreleased", "## 0.2.0")
        self.write("CHANGELOG.md", released)
        self.box.git(self.target, "add", "CHANGELOG.md")
        self.box.git(self.target, "commit", "-q", "-m", "Release")
        self.box.git(self.target, "tag", "v0.2.0")
        corrected = released.replace("Existing entry.", "Corrected entry.")
        self.write("CHANGELOG.md", corrected)
        self.assertIn("ravdo changelog accept <version>", self.check_e2e(1))
        done = self.box.ravdo(self.target, "changelog", "accept", "0.2.0")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        untracked = self.box.git(self.target, "status", "--porcelain", "--untracked-files=all")
        self.assertIn(f"?? {RECORD}", untracked, "the record must be a file git can track")
        self.box.git(self.target, "add", "CHANGELOG.md", RECORD)
        self.box.git(self.target, "commit", "-q", "-m", "Correct a released entry")
        self.check_e2e(0)
        self.write("CHANGELOG.md", corrected.replace("entry.\n", "entry.\n- Late.\n", 1))
        self.assertIn("FAILED: changelog", self.check_e2e(1))

    def test_a_correction_in_a_file_of_an_extra_job_can_be_accepted(self):
        self.project()
        released = SEED.replace("## Unreleased", "## 0.2.0")
        self.write("docs/OTHER.md", released)
        job = "python3 .ravdo/lib/ravdo/changelog_check.py docs/OTHER.md"
        toml = self.target / "ravdo.toml"
        text = toml.read_text(encoding="utf-8")
        self.assertNotIn("[check", text)
        toml.write_text(text + f'\n[check.extra]\nnotes = "{job}"\n', encoding="utf-8")
        self.box.git(self.target, "add", "docs/OTHER.md", "ravdo.toml")
        self.box.git(self.target, "commit", "-q", "-m", "Release")
        self.box.git(self.target, "tag", "v0.2.0")
        self.check(0)
        self.write("docs/OTHER.md", released.replace("Existing entry.", "Corrected entry."))
        self.assertIn("changelog accept <version> --file docs/OTHER.md", self.check(1))
        self.accept("0.2.0", "--file", "docs/OTHER.md")
        self.check(0)

    def test_an_entry_for_a_deleted_file_fails_check_with_or_without_the_guard(self):
        self.project()
        released = SEED.replace("## Unreleased", "## 0.2.0")
        self.write("docs/OTHER.md", released)
        self.box.git(self.target, "add", "docs/OTHER.md")
        self.box.git(self.target, "commit", "-q", "-m", "Release")
        self.box.git(self.target, "tag", "v0.2.0")
        self.write("docs/OTHER.md", released.replace("Existing entry.", "Corrected entry."))
        self.accept("0.2.0", "--file", "docs/OTHER.md")
        self.check(0)
        (self.target / "docs" / "OTHER.md").unlink()
        toml = self.target / "ravdo.toml"
        text = toml.read_text(encoding="utf-8")
        for settings in ("", "\n[check]\nchangelog_guard = false\n"):
            with self.subTest(settings=settings):
                toml.write_text(text + settings, encoding="utf-8")
                out = self.check(1)
                self.assertIn("no file in the project at docs/OTHER.md", out)
                self.assertIn("FAILED: acceptance record", out)
        self.write(RECORD, "{}\n")  # as the message says: delete the path's entry
        self.check(0)

    def test_a_new_project_without_a_changelog_passes(self):
        self.project()
        self.assertIn("no file at CHANGELOG.md; nothing to check", self.check(0))

    def test_opting_out_of_the_union_rule_drops_the_step(self):
        self.project("--changelog", "")
        self.write("CHANGELOG.md", TWICE)
        self.assertNotIn("== changelog", self.check(0))

    def test_the_guard_setting_drops_the_step_and_keeps_the_union_rule(self):
        self.project()
        self.write("CHANGELOG.md", TWICE)
        self.assertIn("FAILED: changelog", self.check(1))
        toml = self.target / "ravdo.toml"
        text = toml.read_text(encoding="utf-8")
        toml.write_text(text + "\n[check]\nchangelog_guard = false\n", encoding="utf-8")
        self.assertNotIn("== changelog", self.check(0))
        attr = self.box.git(self.target, "check-attr", "merge", "--", "CHANGELOG.md")
        self.assertEqual(attr.strip(), "CHANGELOG.md: merge: union")


class MissingFileEntryTest(unittest.TestCase):
    """The `acceptance record` step of `check` names a record entry whose file is missing from
    the project, whatever the changelog settings are (RV-257)."""

    STEP = "acceptance record"
    SETTINGS = (
        {},
        {"check": {"changelog_guard": False}},
        {"project": {"changelog": ""}},
        {"project": {"changelog": "docs/NEWS.md"}},
    )

    def setUp(self):
        self.root = support.mkdtemp() / "project"
        (self.root / "docs").mkdir(parents=True)
        (self.root / CHANGELOG).parent.mkdir(exist_ok=True)
        (self.root / CHANGELOG).write_text(SEED, encoding="utf-8")
        self.record = self.root / RECORD

    def steps(self, settings: dict) -> dict:
        data = config.merge(config.DEFAULTS, settings)
        return dict(check.quick_steps(config.Config(self.root, data)))

    def run_step(self, data, settings: dict | None = None) -> tuple[int, str]:
        self.record.write_text(json.dumps(data), encoding="utf-8")
        steps = self.steps(settings or {})
        self.assertIn(self.STEP, steps)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = steps[self.STEP]()
        return rc, out.getvalue()

    def missing(self, path: str, sections: str = "'## 0.2.0'") -> str:
        return (
            f"changelog check: no file in the project at {path}, but {RECORD} still accepts a "
            f"correction of {sections} in it; restore the file, or, if it was removed or moved "
            f'on purpose, delete "{path}" there and commit the record'
        )

    def test_an_entry_for_a_missing_file_fails_whatever_the_changelog_settings_are(self):
        for settings in self.SETTINGS:
            with self.subTest(settings=settings):
                rc, out = self.run_step({"docs/GONE.md": {"0.2.0": "sha256:x"}}, settings)
                self.assertEqual(rc, 1, out)
                self.assertIn(self.missing("docs/GONE.md"), out)

    def test_each_missing_file_is_named_once_with_its_versions(self):
        entry = {"0.2.0": "sha256:x"}
        data = {
            CHANGELOG: entry,
            "GONE.md": {"0.2.0": "sha256:x", "0.1.0": "sha256:y"},
            "docs/GONE.md": entry,
        }
        rc, out = self.run_step(data)
        self.assertEqual(rc, 1, out)
        self.assertEqual(
            out.splitlines(),
            [self.missing("GONE.md", "'## 0.2.0', '## 0.1.0'"), self.missing("docs/GONE.md")],
        )

    def test_entries_for_files_in_the_project_pass_silently(self):
        (self.root / "docs" / "OTHER.md").write_text(SEED, encoding="utf-8")
        for path in (CHANGELOG, f"./{CHANGELOG}", "docs/OTHER.md"):
            with self.subTest(path=path):
                self.assertEqual(self.run_step({path: {"0.2.0": "sha256:x"}}), (0, ""))

    def test_a_path_that_is_no_file_in_the_project_fails(self):
        outside = self.root.parent / "NEWS.md"
        outside.write_text(SEED, encoding="utf-8")
        for path in ("../NEWS.md", str(outside), "docs", "", f"{CHANGELOG}/x", "x" * 5000):
            with self.subTest(path=path[:60]):
                rc, out = self.run_step({path: {"0.2.0": "sha256:x"}})
                self.assertEqual(rc, 1, out)
                self.assertIn(self.missing(path), out)

    def test_a_table_that_accepts_nothing_passes(self):
        for data in ({}, {"docs/GONE.md": {}}):
            with self.subTest(data=data):
                self.assertEqual(self.run_step(data), (0, ""))

    def test_a_record_that_cannot_be_used_fails(self):
        for label, content in (("conflict markers", "<<<<<<< ours\n{}\n"), ("a list", "[]\n")):
            with self.subTest(label):
                self.record.write_text(content, encoding="utf-8")
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = self.steps({"check": {"changelog_guard": False}})[self.STEP]()
                self.assertEqual(rc, 1, out.getvalue())
                self.assertIn(f"cannot use {RECORD}", out.getvalue())
        self.record.unlink()
        self.record.mkdir()
        self.assertIn(self.STEP, self.steps({}))

    def test_the_step_follows_the_changelog_step_and_only_a_record_adds_it(self):
        for settings in self.SETTINGS:
            with self.subTest(settings=settings):
                self.assertNotIn(self.STEP, self.steps(settings))
        self.record.write_text("{}\n", encoding="utf-8")
        names = list(self.steps({}))
        self.assertEqual(names.index(self.STEP), names.index("changelog") + 1)


class ConfiguredValueTest(unittest.TestCase):
    """Values of [project] changelog that name no file to check."""

    def step(self, value) -> tuple[int, str]:
        root = support.mkdtemp()
        (root / "docs").mkdir()
        (root / "CHANGELOG.md").write_text(TWICE, encoding="utf-8")
        data = config.merge(config.DEFAULTS, {"project": {"changelog": value}})
        steps = dict(check.quick_steps(config.Config(root, data)))
        self.assertIn("changelog", steps)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = steps["changelog"]()
        return rc, out.getvalue()

    def test_a_value_that_is_no_path_inside_the_project_warns_and_passes(self):
        for value in ("../NEWS.md", "/etc/NEWS.md", "docs/", False):
            with self.subTest(value=value):
                rc, out = self.step(value)
                self.assertEqual(rc, 0, out)
                self.assertIn("warning: [project] changelog", out)

    def test_a_directory_is_not_read(self):
        rc, out = self.step("docs")
        self.assertEqual(rc, 0, out)
        self.assertIn("no file at docs; nothing to check", out)


class GuardSettingTest(unittest.TestCase):
    """[check] changelog_guard: only the boolean false removes the step."""

    def steps(self, **check_table) -> dict:
        root = support.mkdtemp()
        (root / "CHANGELOG.md").write_text(TWICE, encoding="utf-8")
        data = config.merge(config.DEFAULTS, {"check": check_table})
        return dict(check.quick_steps(config.Config(root, data)))

    def run_step(self, steps: dict) -> tuple[int, str]:
        self.assertIn("changelog", steps)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = steps["changelog"]()
        return rc, out.getvalue()

    def test_false_removes_only_the_changelog_step(self):
        on, off = self.steps(), self.steps(changelog_guard=False)
        self.assertEqual(list(off), [name for name in on if name != "changelog"])

    def test_the_guard_is_on_when_the_setting_is_absent_or_true(self):
        for table in ({}, {"changelog_guard": True}):
            with self.subTest(table=table):
                rc, out = self.run_step(self.steps(**table))
                self.assertEqual(rc, 1, out)
                self.assertNotIn("changelog_guard", out)

    def test_a_value_that_is_not_a_boolean_warns_and_keeps_the_guard_on(self):
        for value in ("false", 0, ""):
            with self.subTest(value=value):
                rc, out = self.run_step(self.steps(changelog_guard=value))
                self.assertEqual(rc, 1, out)
                self.assertIn(f"warning: [check] changelog_guard {value!r} is not true or", out)


if __name__ == "__main__":
    unittest.main()
