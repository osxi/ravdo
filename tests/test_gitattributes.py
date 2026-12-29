"""init and upgrade ship `merge=union` for the project's changelog (RV-187).

Every rule is checked with real git (`check-attr`, `merge`), not by reading the pattern back.
"""

import contextlib
import io
import tomllib
import unittest

import support
from ravdo import config, doctor_checks, init
from test_changelog_merge import ENTRY_A, ENTRY_B, SEED
from test_init_self import fake_repo
from test_install import COMMITTED, InstallTestCase, Sandbox
from upgrade_cases import UpgradeTestCase

BEGIN = b"# ravdo:begin\n"
OWN = b"# the project's rules\n*.png binary\n*.sh text eol=lf"  # no final newline on purpose


class AttributeCase(unittest.TestCase):
    """A bare git repo plus a config, driven through init.apply_blocks."""

    def setUp(self):
        self.box = Sandbox()
        self.addCleanup(self.box.cleanup)
        self.root = self.box.base / "project"
        self.root.mkdir()
        self.box.git(self.root, "init", "-q")
        self.path = self.root / ".gitattributes"

    def apply(self, mode=None, **project):
        over = {"project": {"name": "demo", **project}}
        if mode:
            over["ravdo"] = {"mode": mode}
        data = config.merge(config.DEFAULTS, over)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            changed = init.apply_blocks(self.root, config.Config(self.root, data))
        self.stderr = err.getvalue()
        return ".gitattributes" in changed

    def merge_attr(self, path):
        out = self.box.git(self.root, "check-attr", "merge", "--", path)
        return out.strip().rpartition(": ")[2]


class RuleTest(AttributeCase):
    def test_default_path_is_the_root_changelog_only(self):
        self.assertTrue(self.apply())
        self.assertEqual(self.merge_attr("CHANGELOG.md"), "union")
        self.assertEqual(self.merge_attr("vendor/CHANGELOG.md"), "unspecified")
        self.assertEqual(self.merge_attr("README.md"), "unspecified")

    def test_configured_path_replaces_the_default(self):
        self.assertTrue(self.apply(changelog="./docs/CHANGES.md"))
        self.assertEqual(self.merge_attr("docs/CHANGES.md"), "union")
        self.assertEqual(self.merge_attr("CHANGELOG.md"), "unspecified")

    def test_paths_with_spaces_and_glob_characters_match_literally(self):
        for path in ("release notes/CHANGE LOG.md", "docs/[all] *?.md", "a b/[x].md", "#1.md"):
            with self.subTest(path=path):
                self.apply(changelog=path)
                self.assertEqual(self.merge_attr(path), "union")
        self.apply(changelog="docs/[ab].md")
        self.assertEqual(self.merge_attr("docs/a.md"), "unspecified")

    def test_existing_rules_keep_their_bytes_and_a_second_run_changes_nothing(self):
        self.path.write_bytes(OWN)
        self.assertTrue(self.apply())
        written = self.path.read_bytes()
        self.assertTrue(written.startswith(BEGIN), written)
        self.assertTrue(written.endswith(b"\n\n" + OWN), written)
        self.assertEqual(self.merge_attr("CHANGELOG.md"), "union")
        self.assertEqual(self.merge_attr("logo.png"), "unset")
        self.assertFalse(self.apply())
        self.assertEqual(self.path.read_bytes(), written)

    def test_the_projects_own_merge_rule_for_the_changelog_still_wins(self):
        self.path.write_bytes(b"*.md merge=binary\n")
        self.apply()
        self.assertEqual(self.merge_attr("CHANGELOG.md"), "binary")

    def test_a_changed_path_updates_the_block_in_place(self):
        self.path.write_bytes(b"*.png binary\n")
        self.apply()
        moved = b"# above\n" + self.path.read_bytes() + b"# below\n"
        self.path.write_bytes(moved)
        self.assertTrue(self.apply(changelog="NEWS.md"))
        self.assertEqual(self.path.read_bytes(), moved.replace(b"/CHANGELOG.md", b"/NEWS.md"))

    def test_crlf_and_bom_files_keep_their_bytes(self):
        own = b"*.png binary\r\n"
        self.path.write_bytes(b"\xef\xbb\xbf" + own)
        self.apply()
        written = self.path.read_bytes()
        self.assertTrue(written.startswith(b"\xef\xbb\xbf# ravdo:begin\r\n"), written)
        self.assertTrue(written.endswith(b"\r\n\r\n" + own), written)
        self.assertNotIn(b"\n", written.replace(b"\r\n", b""))
        self.assertEqual(self.merge_attr("CHANGELOG.md"), "union")
        self.assertFalse(self.apply())

    def test_non_utf8_rules_are_kept(self):
        own = b"# caf\xe9\n*.png binary\n"
        self.path.write_bytes(own)
        self.apply()
        self.assertTrue(self.path.read_bytes().endswith(own))

    def linguist(self, path):
        names = ("linguist-vendored", "linguist-generated")
        out = self.box.git(self.root, "check-attr", *names, "--", path)
        return tuple(line.rpartition(": ")[2] for line in out.splitlines())

    def test_only_the_framework_folder_is_vendored_and_nothing_is_generated(self):
        self.path.write_bytes(OWN)
        self.apply()
        self.assertIn(b"\n/.ravdo/** linguist-vendored\n", self.path.read_bytes())
        for path in (".ravdo/ravdo", ".ravdo/lib/ravdo/cli.py"):
            self.assertEqual(self.linguist(path), ("set", "unspecified"), path)
        for path in ("src/x.py", "AGENTS.md", "ravdo.toml", "docs/.ravdo/x", ".ravdo.py"):
            self.assertEqual(self.linguist(path), ("unspecified", "unspecified"), path)

    def test_an_empty_path_keeps_the_block_for_the_framework_folder(self):
        self.path.write_bytes(OWN)
        self.apply()
        self.assertTrue(self.apply(changelog=""))
        written = self.path.read_bytes()
        self.assertTrue(written.startswith(BEGIN), written)
        self.assertTrue(written.endswith(b"\n\n" + OWN), written)
        self.assertNotIn(b"merge=union", written)
        self.assertEqual(self.linguist(".ravdo/ravdo"), ("set", "unspecified"))
        self.assertEqual(self.merge_attr("CHANGELOG.md"), "unspecified")
        self.assertFalse(self.apply(changelog=""))

    def test_self_mode_gets_no_vendored_line(self):
        self.apply(mode="self")
        self.assertNotIn(b"linguist", self.path.read_bytes())

    def test_self_mode_with_an_empty_path_writes_nothing_and_drops_an_earlier_block(self):
        self.assertFalse(self.apply(mode="self", changelog=""))
        self.assertFalse(self.path.exists())
        self.path.write_bytes(OWN)
        self.apply(mode="self")
        self.assertTrue(self.apply(mode="self", changelog=""))
        self.assertEqual(self.path.read_bytes(), OWN)

    def test_opting_out_in_self_mode_removes_a_file_that_held_only_the_block(self):
        self.apply(mode="self")
        self.assertTrue(self.apply(mode="self", changelog=""))
        self.assertFalse(self.path.exists())

    def test_an_unusable_path_warns_and_leaves_the_file_alone(self):
        self.path.write_bytes(OWN)
        for bad in ("/etc/CHANGELOG.md", "../CHANGELOG.md", "docs/", ".", "a\nb.md", 7, False):
            with self.subTest(bad=bad):
                self.assertFalse(self.apply(changelog=bad))
                self.assertIn("[project] changelog", self.stderr)
                self.assertEqual(self.path.read_bytes(), OWN)

    def test_a_symlinked_gitattributes_is_not_written_through(self):
        other = self.root / "shared-attributes"
        other.write_bytes(OWN)
        self.path.symlink_to(other.name)
        self.assertFalse(self.apply())
        self.assertIn(".gitattributes", self.stderr)
        self.assertEqual(other.read_bytes(), OWN)

    def test_doctor_knows_the_key(self):
        self.assertEqual(doctor_checks.unknown_keys({"project": {"changelog": "NEWS.md"}}), [])


class InitTest(InstallTestCase):
    @support.slow
    def test_new_project_merges_two_changelog_entries_without_a_conflict(self):
        target = self.box.base / "fresh"
        self.install_ok(target)
        self.assertIn(".gitattributes", self.committed(target))
        log = target / "CHANGELOG.md"
        log.write_text(SEED)
        self.box.git(target, "add", "CHANGELOG.md")
        self.box.git(target, "commit", "-q", "-m", "Changelog")
        base = self.box.git(target, "branch", "--show-current").strip()
        for name, entry in (("slice-a", ENTRY_A), ("slice-b", ENTRY_B)):
            self.box.git(target, "checkout", "-q", "-b", name, base)
            log.write_text(SEED.replace("## Unreleased\n", "## Unreleased\n" + entry))
            self.box.git(target, "commit", "-q", "-am", name)
        self.box.git(target, "checkout", "-q", base)
        self.box.git(target, "merge", "--no-ff", "--no-edit", "slice-a")
        self.box.git(target, "merge", "--no-ff", "--no-edit", "slice-b")
        self.assertIn(ENTRY_A, log.read_text())
        self.assertIn(ENTRY_B, log.read_text())

    @support.slow
    def test_existing_tracked_rules_are_kept_and_the_install_commit_holds_the_block(self):
        target = self.box.existing_repo()
        (target / ".gitattributes").write_bytes(OWN)
        self.box.git(target, "add", ".gitattributes")
        self.box.git(target, "commit", "-q", "-m", "Attributes")
        self.install_ok(target)
        self.assertIn(".gitattributes", self.committed(target))
        self.assertTrue((target / ".gitattributes").read_bytes().endswith(OWN))
        self.assertIn("union", self.box.git(target, "check-attr", "merge", "--", "CHANGELOG.md"))
        attr = ("check-attr", "linguist-vendored", "--", ".ravdo/ravdo", "ravdo.toml")
        self.assertEqual(
            self.box.git(target, *attr),
            ".ravdo/ravdo: linguist-vendored: set\nravdo.toml: linguist-vendored: unspecified\n",
        )
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_a_dirty_gitattributes_is_refused_even_with_allow_dirty(self):
        target = self.box.existing_repo()
        (target / ".gitattributes").write_bytes(OWN)
        done = self.box.install(target, "--yes", "--allow-dirty")
        self.assertNotEqual(done.returncode, 0, done.stdout)
        self.assertIn(".gitattributes", done.stderr)
        self.assertEqual((target / ".gitattributes").read_bytes(), OWN)

    @support.slow
    def test_the_changelog_flag_puts_the_key_and_its_rule_in_the_install_commit(self):
        target = self.box.base / "moved"
        self.install_ok(target, "--yes", "--changelog", "./release notes/NEWS.md")
        self.assert_installed(target)
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertEqual(data["project"]["changelog"], "release notes/NEWS.md")
        self.assertLessEqual({"ravdo.toml", ".gitattributes"}, self.committed(target))
        for path, attr in (("release notes/NEWS.md", "union"), ("CHANGELOG.md", "unspecified")):
            out = self.box.git(target, "check-attr", "--cached", "merge", "--", path)
            self.assertEqual(out.strip().rpartition(": ")[2], attr, path)

    @support.slow
    def test_a_changelog_name_beyond_the_basic_plane_installs(self):
        target = self.box.base / "wide"
        path = "notes-\U0001f4dd.md"
        self.install_ok(target, "--yes", "--changelog", path)
        self.assert_installed(target)
        data = tomllib.loads((target / "ravdo.toml").read_text(encoding="utf-8"))
        self.assertEqual(data["project"]["changelog"], path)
        out = self.box.git(target, "check-attr", "--cached", "merge", "--", path)
        self.assertEqual(out.strip().rpartition(": ")[2], "union")

    @support.slow
    def test_an_empty_changelog_flag_records_the_opt_out_and_writes_only_the_vendored_line(self):
        target = self.box.base / "none"
        self.install_ok(target, "--yes", "--changelog", "")
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertEqual(data["project"]["changelog"], "")
        written = (target / ".gitattributes").read_bytes()
        self.assertIn(b"/.ravdo/** linguist-vendored\n", written)
        self.assertNotIn(b"merge=union", written)
        self.assertIn(".gitattributes", self.committed(target))

    @support.slow
    def test_without_the_flag_the_key_is_left_out(self):
        target = self.box.base / "plain"
        self.install_ok(target, "--yes")
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertNotIn("changelog", data["project"])

    def test_an_unusable_changelog_flag_is_refused_before_anything_is_written(self):
        # the last one is how a byte that is not UTF-8 arrives in an argument
        paths = ("../NEWS.md", "/etc/NEWS.md", "docs/", ".", "a\nb.md", "\udcff.md")
        for number, bad in enumerate(paths):
            with self.subTest(bad=bad):
                target = self.box.base / f"bad-{number}"
                done = self.box.install(target, "--yes", "--changelog", bad)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn("changelog", done.stderr)
                self.assertFalse(target.exists())


@support.slow
class UpgradeAttributesTest(UpgradeTestCase):
    def older(self, attributes: bytes):
        """An install from before the rule: `.gitattributes` holds only `attributes`."""
        target = self.installed()
        path = target / ".gitattributes"
        path.write_bytes(attributes)
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "--allow-empty", "-m", "Older install")
        return target, path

    def test_upgrade_refreshes_the_old_comment_without_changing_the_rule(self):
        old = (
            BEGIN + b"# Parallel slices each add a changelog entry; "
            b"union keeps both sides when they merge.\n"
            + b"/CHANGELOG.md merge=union\n# ravdo:end\n\n"
            + OWN
        )
        target, path = self.older(old)
        self.upgrade(target, "--from", str(self.source("0.1.1")))
        new = old.replace(
            old.splitlines()[1], b"# Keep both sides when branches edit the changelog."
        ).replace(
            b"# ravdo:end",
            b"# Leave ravdo's own files out of the language statistics.\n"
            b"/.ravdo/** linguist-vendored\n# ravdo:end",
        )
        self.assertEqual(path.read_bytes(), new)
        self.assertIn("union", self.box.git(target, "check-attr", "merge", "--", "CHANGELOG.md"))

    def test_upgrade_adds_the_rule_without_touching_other_rules(self):
        target, path = self.older(OWN)
        self.upgrade(target, "--from", str(self.source("0.1.1")))
        written = path.read_bytes()
        self.assertTrue(written.startswith(BEGIN), written)
        self.assertTrue(written.endswith(b"\n\n" + OWN), written)
        self.assertIn("union", self.box.git(target, "check-attr", "merge", "--", "CHANGELOG.md"))
        attr = self.box.git(target, "check-attr", "linguist-vendored", "--", ".ravdo/ravdo")
        self.assertIn("linguist-vendored: set", attr)
        self.assertIn(".gitattributes", self.committed(target))
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_upgrade_with_an_empty_changelog_creates_the_vendored_line(self):
        target = self.installed()
        toml = target / "ravdo.toml"
        toml.write_text(toml.read_text().replace("[project]\n", '[project]\nchangelog = ""\n'))
        (target / ".gitattributes").unlink()
        self.box.git(target, "commit", "-q", "-am", "No changelog, older install")
        self.upgrade(target, "--from", str(self.source("0.1.1")))
        attr = self.box.git(target, "check-attr", "linguist-vendored", "--", ".ravdo/ravdo")
        self.assertIn("linguist-vendored: set", attr)
        self.assertIn(".gitattributes", self.committed(target))
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_upgrade_creates_the_file_for_the_configured_path(self):
        target = self.installed()
        toml = target / "ravdo.toml"
        toml.write_text(
            toml.read_text().replace("[project]\n", '[project]\nchangelog = "docs/NEWS.md"\n')
        )
        (target / ".gitattributes").unlink(missing_ok=True)
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "Configure the changelog")
        self.upgrade(target, "--from", str(self.source("0.1.1")))
        self.assertIn("union", self.box.git(target, "check-attr", "merge", "--", "docs/NEWS.md"))
        self.assertIn(".gitattributes", self.committed(target))

    def test_sync_agents_applies_a_changed_path_at_the_installed_version(self):
        old = self.source("0.1.0")
        target = self.box.existing_repo()
        done = self.box.run(
            [str(old / "framework" / "ravdo"), "init", str(target), *COMMITTED, "--yes"],
            self.box.base,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        toml = target / "ravdo.toml"
        toml.write_text(
            toml.read_text().replace("[project]\n", '[project]\nchangelog = "NEWS.md"\n')
        )
        self.box.git(target, "commit", "-q", "-am", "Move the changelog")
        self.upgrade(target, "--sync-agents", "--from", str(old))
        self.assertIn("union", self.box.git(target, "check-attr", "merge", "--", "NEWS.md"))
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_sync_agents_writes_the_rule_while_the_changelog_guard_is_off(self):
        old = self.source("0.1.0")
        target = self.box.existing_repo()
        done = self.box.run(
            [str(old / "framework" / "ravdo"), "init", str(target), *COMMITTED, "--yes"],
            self.box.base,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        toml = target / "ravdo.toml"
        toml.write_text(toml.read_text() + "\n[check]\nchangelog_guard = false\n")
        (target / ".gitattributes").unlink()
        self.box.git(target, "commit", "-q", "-am", "Turn the guard off")
        self.upgrade(target, "--sync-agents", "--from", str(old))
        self.assertIn("union", self.box.git(target, "check-attr", "merge", "--", "CHANGELOG.md"))
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")


class SelfModeTest(unittest.TestCase):
    def test_init_self_writes_the_rule_for_the_configured_path(self):
        root = fake_repo()
        toml = root / "ravdo.toml"
        toml.write_text(toml.read_text() + 'changelog = "framework/CHANGELOG.md"\n')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(init.init_self(root), 0)
        self.assertIn(
            "/framework/CHANGELOG.md merge=union\n", (root / ".gitattributes").read_text()
        )

    def test_the_repo_file_is_what_ravdo_writes(self):
        root = support.mkdtemp()
        before = (support.REPO / ".gitattributes").read_bytes()
        (root / ".gitattributes").write_bytes(before)
        init.apply_blocks(root, config.load(support.REPO))
        self.assertEqual((root / ".gitattributes").read_bytes(), before)
        self.assertIn(BEGIN, before)


if __name__ == "__main__":
    unittest.main()
