"""A release heading edit that union merge keeps silently fails the `changelog` job (RV-188),
and the `changelog` step of `check` in a project that gets the union rule (RV-211)."""

import contextlib
import io
import os
import subprocess
import unittest
from unittest import mock

import support
from ravdo import changelog_check, check, config
from test_changelog_merge import CHANGELOG, ENTRY_A, SEED, must
from test_install import InstallTestCase

SCRIPT = "framework/lib/ravdo/changelog_check.py"


class ChangelogJobCase(unittest.TestCase):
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

    def judge(self, text: str) -> subprocess.CompletedProcess:
        self.log.write_text(text, encoding="utf-8")
        return self.run_job()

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


class ReleasedSectionMergeTest(ChangelogJobCase):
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

    def release(self, text: str, *tag: str) -> None:
        must(self.root, "init", "-q", "-b", "main")
        self.log.write_text(text, encoding="utf-8")
        must(self.root, "add", CHANGELOG)
        must(self.root, "commit", "-q", "-m", "release")
        if tag:
            must(self.root, "tag", *tag)

    def assert_job(self, text: str, returncode: int, *parts: str) -> str:
        proc = self.judge(text)
        self.assertEqual(proc.returncode, returncode, proc.stdout + proc.stderr)
        for part in parts:
            self.assertIn(part, proc.stdout)
        return proc.stdout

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
        self.release(released, "-a", "-m", "release", "0.2.0")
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


class RepoCheckTest(unittest.TestCase):
    """`check` in this repository guards the changelog once (RV-222)."""

    def test_check_has_one_changelog_guard(self):
        cfg = config.load(support.REPO)
        names = [name for name, _ in check.quick_steps(cfg)]
        names += cfg.get("check", "jobs") + list(cfg.get("check", "extra"))
        self.assertEqual(names.count("changelog"), 1, names)


class InstalledProjectTest(InstallTestCase):
    """`.ravdo/ravdo check` in a project made by `ravdo init` guards [project] changelog."""

    def project(self, *flags):
        self.target = self.box.base / "fresh"
        self.install_ok(self.target, "--yes", *flags)

    def write(self, name: str, text: str) -> None:
        (self.target / name).parent.mkdir(parents=True, exist_ok=True)
        (self.target / name).write_text(text, encoding="utf-8")

    def check(self, returncode: int) -> str:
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

    def test_an_entry_added_to_a_tagged_release_fails_check(self):
        self.project("--changelog", "./release notes/NEWS.md")
        released = SEED.replace("## Unreleased", "## 0.2.0")
        self.write("release notes/NEWS.md", released)
        self.box.git(self.target, "add", "release notes/NEWS.md")
        self.box.git(self.target, "commit", "-q", "-m", "Release")
        self.box.git(self.target, "tag", "v0.2.0")
        self.check(0)
        self.write("release notes/NEWS.md", released.replace("entry.\n", "entry.\n- Late.\n"))
        out = self.check(1)
        self.assertIn("release notes/NEWS.md:5: 1 line in '## 0.2.0' is not in tag v0.2.0", out)
        self.assertIn("FAILED: changelog", out)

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
