"""What `ravdo upgrade` refuses, plans and prints, asked of the side that decides it (RV-431).

Nothing here hands over to another process: `upgrade_to` is the target release's side and
`upgrade_from` the installed one, both through `upgrade.main`. test_upgrade.py has a real command
for each kind of refusal, and test_upgrade_stopped.py the upgrades that end after the first write.
"""

import contextlib
import io
import os
import shlex
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import support
from ravdo import blocks, config, init, upgrade
from test_install import NOT_UTF8, denied_read, link_entry_files, tree_bytes
from upgrade_cases import UpgradeTestCase

DIAGNOSTIC = (
    "managed files differ from .ravdo/lock.json:\n  .ravdo/templates/task.md\n"
    "move local changes out of .ravdo/ (plugins go in .ravdo-plugins/), "
    "or pass --force to replace them"
)


class TargetSideTest(UpgradeTestCase):
    """The release being installed is this checkout."""

    def upgrade_here(self, target, *flags, version=None):
        with patch.object(init, "version", return_value=version or init.version()):
            return self.upgrade_to(support.REPO, target, *flags)

    def edit(self, target):
        path = target / ".ravdo/templates/task.md"
        path.write_text(path.read_text() + "local tweak\n")

    def test_a_dirty_tree_is_refused_with_force_too(self):
        target = self.installed()
        (target / "README.md").write_text("# changed\n")
        done = self.upgrade_here(target, "--force")
        self.assert_refused(done, "uncommitted changes")
        self.assertNotIn("managed files differ", done.stderr)
        self.assertEqual(self.lock(target)["version"], "0.1.0")

    def test_a_committed_edit_of_a_managed_file_is_refused_without_force(self):
        target = self.installed()
        self.edit(target)
        self.commit_all(target, "Tweak the task template")
        before = tree_bytes(target)
        done = self.upgrade_here(target)
        self.assert_refused(done, DIAGNOSTIC)
        self.assertNotIn("uncommitted changes", done.stderr)
        self.assertEqual(self.commits(target)[0], "Tweak the task template")
        self.assertEqual(tree_bytes(target), before)

    def test_check_reports_an_edited_file_in_the_words_of_the_refusal(self):
        target = self.installed()
        self.edit(target)
        before = tree_bytes(target)
        done = self.upgrade_here(target, "--check")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertIn(DIAGNOSTIC, done.stdout)
        self.assertEqual(tree_bytes(target), before)

    def test_an_older_release_is_refused(self):
        target = self.installed()
        done = self.upgrade_here(target, version="0.0.9")
        self.assert_refused(done, "v0.0.9 is older than the installed v0.1.0")

    def test_the_installed_version_is_up_to_date(self):
        target = self.installed()
        before = tree_bytes(target)
        done = self.upgrade_here(target, version="0.1.0")
        self.assertEqual((done.returncode, done.stdout), (0, "ravdo: up to date (v0.1.0)\n"))
        self.assertEqual(tree_bytes(target), before)

    def test_permission_error_is_named_before_upgrade_writes(self):
        target = self.installed()
        before = tree_bytes(target)
        with denied_read(target / "AGENTS.md"):
            done = self.upgrade_here(target)
        self.assert_refused(done, "cannot read: AGENTS.md;", "nothing was written")
        self.assertEqual(tree_bytes(target), before)
        self.assertEqual(self.commits(target), ["Install ravdo v0.1.0", "First commit"])
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")


class SyncAgentsVersionTest(UpgradeTestCase):
    """`--sync-agents` in this process, with this checkout as the target release."""

    def sync(self, target, *flags):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = upgrade.main(config.load(target), ["--sync-agents", *flags])
        return SimpleNamespace(returncode=rc, stdout=out.getvalue(), stderr=err.getvalue())

    def test_sync_refuses_a_release_of_another_version(self):
        target = self.installed()
        before = tree_bytes(target)
        for flags in ((), ("--check",)):
            with self.subTest(flags=flags):
                done = self.sync(target, *flags)
                self.assertEqual((done.returncode, done.stdout), (1, ""))
                self.assertEqual(
                    done.stderr,
                    "ravdo: --sync-agents works at the installed version v0.1.0; "
                    f"v{init.version()} is a release\n",
                )
        self.assertEqual(tree_bytes(target), before)

    def test_sync_with_check_reports_and_changes_nothing(self):
        target = self.installed()
        before = tree_bytes(target)
        with patch.object(init, "version", return_value="0.1.0"):
            done = self.sync(target, "--check")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertIn("installed v0.1.0; available v0.1.0 (source: local)", done.stdout)
        self.assertIn("(no changelog entries)", done.stdout)
        self.assertTrue(done.stdout.splitlines()[-1].endswith(" --sync-agents"), done.stdout)
        self.assertEqual(tree_bytes(target), before)


class InstalledSideTest(UpgradeTestCase):
    """Finding the release, up to the command that hands over to it."""

    def tagged(self, *tags) -> Path:
        """A repository with a framework/ of one commit per tag, which names its version."""
        source = self.box.base / "releases"
        (source / "framework").mkdir(parents=True)
        (source / "framework/ravdo").write_text("the entry file\n")
        self.box.git(source, "init", "-q")
        for tag in tags:
            (source / "framework/VERSION").write_text(tag[1:] + "\n")
            self.commit_all(source, f"Release {tag}")
            self.box.git(source, "tag", tag)
        return source

    def test_an_unknown_tag_lists_the_available_tags_without_a_git_error(self):
        target = self.installed()
        source = self.tagged("v0.1.1", "v0.1.2")
        done = self.upgrade_from(target, "--from", source.as_uri(), "--to", "9.9.9")
        self.assert_refused(
            done,
            f"tag v9.9.9 not found at {source.as_uri()}",
            "available tags: v0.1.1, v0.1.2",
        )
        for raw in ("git clone", "Remote branch", "ravdo-upgrade-"):
            self.assertNotIn(raw, done.stderr)
        self.box.git(source, "tag", "-d", "v0.1.1", "v0.1.2")
        done = self.upgrade_from(target, "--from", str(source), "--to", "v9.9.9")
        self.assert_refused(done, f"tag v9.9.9 not found at {source}", "available tags: none")

    def handed_over(self, target, *args):
        """The arguments and the next command that the target release gets, and its version."""
        seen = []

        def run_target(cmd, root, env):
            self.assertEqual(root, target)
            version = Path(cmd[1]).with_name("VERSION").read_text().strip()
            seen.append((cmd[2:], env["RAVDO_UPGRADE_NEXT_COMMAND"], version))
            return 0

        with patch.object(upgrade, "run_target", run_target):
            done = self.upgrade_from(target, *args)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(seen), 1)
        return seen[0]

    def test_the_target_gets_the_flags_and_the_command_that_applies_a_check(self):
        target = self.installed()
        url = self.tagged("v0.1.1", "v0.1.2").as_uri()
        chosen = ["--from", url, "--to", "v0.1.1", "--force"]
        args, following, version = self.handed_over(target, "--check", *chosen)
        self.assertEqual(args, ["upgrade", "--label", url, "--check", "--force"])
        self.assertEqual(shlex.split(following), [".ravdo/ravdo", "upgrade", *chosen])
        self.assertEqual(version, "0.1.1")

    def test_without_to_the_highest_of_several_tags_is_fetched(self):
        target = self.installed()
        source = self.tagged("v0.1.9", "v0.1.10", "v0.1.2")
        self.box.git(source, "tag", "not-a-release")
        args, _, version = self.handed_over(target, "--from", source.as_uri(), "--sync-agents")
        self.assertEqual(version, "0.1.10")
        self.assertEqual(args, ["upgrade", "--label", source.as_uri(), "--sync-agents"])


class BlockFilesTest(UpgradeTestCase):
    """Which instruction files an upgrade must be able to read, and what it makes of them."""

    MANAGED = "<!-- ravdo:begin -->\nold\n<!-- ravdo:end -->\n"

    def problem(self, target) -> str:
        return init.block_problem(target, upgrade.block_files(target, config.load(target)))

    def test_a_block_file_that_is_not_utf8_is_named(self):
        target = self.installed()
        self.assertEqual(self.problem(target), "")
        for name in ("AGENTS.md", "CLAUDE.md", ".gitignore"):
            with self.subTest(name=name):
                path = target / name
                good = path.read_bytes()
                path.write_bytes(good + NOT_UTF8)
                self.assertIn(f"not UTF-8: {name};", self.problem(target))
                path.write_bytes(good)

    def test_without_claude_only_a_claude_md_that_may_hold_a_block_is_read(self):
        target = self.installed()
        self.set_agents(target, "codex")
        path = target / "CLAUDE.md"
        cases = {
            "the block of a dropped agent": (path.read_bytes() + NOT_UTF8, "not UTF-8: CLAUDE.md;"),
            "Latin-1 with a block": (self.MANAGED.encode() + NOT_UTF8, "not UTF-8: CLAUDE.md;"),
            "UTF-16 with a block": (self.MANAGED.encode("utf-16"), "not UTF-8: CLAUDE.md;"),
            "the project's own": (b"# Notes\r\n\r\n" + NOT_UTF8, ""),
        }
        for label, (data, message) in cases.items():
            with self.subTest(label):
                path.write_bytes(data)
                self.assertTrue(self.problem(target).startswith(message), self.problem(target))
                self.assertEqual(bool(self.problem(target)), bool(message))
        path.unlink()
        self.assertEqual(self.problem(target), "")
        path.mkdir()
        self.assertIn("cannot read: CLAUDE.md;", self.problem(target))

    def refresh(self, target, version="0.1.1"):
        """The two steps of an upgrade that write the instruction files."""

        def steps():
            cfg = config.load(target)
            init.apply_blocks(target, cfg)
            upgrade.drop_claude_block(target, cfg)
            return 0

        with patch.object(init, "version", return_value=version):
            self.box.here(steps)

    def linked(self, kind, *agents):
        """A project whose CLAUDE.md and AGENTS.md are the same file, with an outdated block."""
        target = self.init_old(f"{kind}-{'-'.join(agents)}", "--yes")
        self.set_agents(target, *agents)
        (target / "CLAUDE.md").unlink()
        (target / "AGENTS.md").write_text("# mine\n\n" + blocks.block(blocks.MD, "stale"))
        link_entry_files(target, kind)
        return target

    def test_a_linked_claude_md_keeps_the_agents_block(self):
        for agents in (("claude",), ("codex",)):
            for kind in ("forward", "reverse", "hard"):
                with self.subTest(link=kind, agents=agents):
                    target = self.linked(kind, *agents)
                    self.refresh(target)
                    agents_md, claude_md = target / "AGENTS.md", target / "CLAUDE.md"
                    text = agents_md.read_text()
                    self.assertTrue(text.startswith("# mine\n\n"))
                    self.assertIn("## Working agreements", text)
                    self.assertIn("ravdo 0.1.1", text)
                    self.assertEqual(text.count(blocks.MD[0]), 1)
                    self.assertTrue(claude_md.samefile(agents_md))
                    links = {"forward": claude_md, "reverse": agents_md}
                    for path in (agents_md, claude_md):
                        self.assertEqual(path.is_symlink(), path == links.get(kind))

    def test_an_agents_md_that_is_only_the_block_keeps_the_link(self):
        target = self.linked("forward", "codex")
        (target / "AGENTS.md").write_text(blocks.block(blocks.MD, "stale"))
        self.refresh(target)
        self.assertIn("ravdo 0.1.1", (target / "AGENTS.md").read_text())
        self.assertEqual(os.readlink(target / "CLAUDE.md"), "AGENTS.md")

    def test_dropping_claude_at_the_same_version_leaves_a_linked_agents_md_alone(self):
        target = self.installed()
        (target / "CLAUDE.md").unlink()
        link_entry_files(target, "forward")
        self.set_agents(target, "codex")
        before = (target / "AGENTS.md").read_bytes()
        self.assertIn(blocks.MD[0].encode(), before)
        self.refresh(target, "0.1.0")
        self.assertEqual((target / "AGENTS.md").read_bytes(), before)
        self.assertEqual(os.readlink(target / "CLAUDE.md"), "AGENTS.md")

    def test_a_claude_md_with_project_text_keeps_it_when_the_block_goes(self):
        target = self.installed()
        self.set_agents(target, "codex")
        claude = target / "CLAUDE.md"
        own = b"# CLAUDE.md\r\n\r\nMy own rule.\r\n\r\n"
        managed = claude.read_text().split("\n\n", 1)[1].replace("\n", "\r\n").encode()
        below = b"\r\nAnother rule without a final newline."
        claude.write_bytes(own + managed + below)
        self.refresh(target)
        self.assertEqual(claude.read_bytes(), own + below)

    def test_a_claude_md_without_a_block_is_the_projects_own(self):
        target = self.installed()
        self.set_agents(target, "codex")
        own = b"# Notes\r\n\r\n" + NOT_UTF8
        (target / "CLAUDE.md").write_bytes(own)
        self.refresh(target)
        self.assertEqual((target / "CLAUDE.md").read_bytes(), own)

    def test_without_claude_no_claude_md_is_made(self):
        target = self.installed()
        self.set_agents(target, "codex")
        self.refresh(target)
        self.assertFalse((target / "CLAUDE.md").exists())
        self.refresh(target)
        self.assertFalse((target / "CLAUDE.md").exists())


if __name__ == "__main__":
    unittest.main()
