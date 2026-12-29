"""e2e: `ravdo upgrade` moves an installed project from a v0.1.0 fixture to a v0.1.1 (INS-003).

The real command, with its hand-over to the target release: what an upgrade changes, and one of each
kind of refusal. All of them are `support.slow`, for `test --full` (RV-350). What one side of the
hand-over decides alone is in test_upgrade_refusals.py, and what a signal, a hook or an error leaves
is in test_upgrade_stopped.py.
"""

import contextlib
import io
import json
import os
import shlex
import sys
import unittest

import support
from ravdo import blocks, cli, record_links
from test_install import NOT_UTF8, link_entry_files, tree_bytes
from test_telemetry_prices import fake_fetch
from upgrade_cases import UpgradeTestCase, copy_tree, source_template


@support.slow
class SeparateWorkflowUpgradeTest(UpgradeTestCase):
    def test_upgrade_refreshes_the_workflows_instructions_and_leaves_the_stubs(self):
        target = self.installed()
        workflow = self.box.base / "workflow"
        releases = copy_tree(source_template("0.1.0", tag=True), self.box.base / "releases")
        (releases / "framework" / "VERSION").write_text("0.1.1\n")
        self.box.git(releases, "commit", "-qam", "Release v0.1.1")
        self.box.git(releases, "tag", "v0.1.1")
        self.box.env |= {
            "RAVDO_SOURCE": str(releases),  # what the two pins are made from
            "RAVDO_CACHE": str(self.box.base / "cache"),
        }
        done = self.box.ravdo(target, "workflow", "external", str(workflow))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        stubs = [(target / name).read_bytes() for name in ("AGENTS.md", "CLAUDE.md")]
        (workflow / ".gitignore").write_text("telemetry/\n")
        link, mine = self.track_links(workflow)
        done = self.upgrade(target, "--from", str(self.source("0.1.1")))
        self.assertIn(f"in {workflow}; commit it there", done.stdout)
        self.assertEqual([(target / n).read_bytes() for n in ("AGENTS.md", "CLAUDE.md")], stubs)
        self.assertIn("ravdo 0.1.1", (workflow / "AGENTS.md").read_text())
        names = self.box.git(workflow, "ls-files")
        self.assertNotIn(link, names)
        self.assertIn(mine, names)
        self.assertTrue((workflow / link).is_symlink())
        changed = self.box.git(target, "show", "--name-only", "--format=", "HEAD").split()
        self.assertEqual([p for p in changed if not p.startswith(".ravdo/")], [])
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        self.assertNotIn("telemetry", (target / ".gitignore").read_text())


@support.slow
class UpgradeTest(UpgradeTestCase):
    def test_upgrade_adds_the_records_lock_to_an_older_gitignore_block(self):
        target = self.installed()
        path = target / ".gitignore"
        path.write_text(
            path.read_text()
            .replace("/.records.lock/\n", "")
            .replace("".join(f"{line}\n" for line in record_links.IGNORES), "")
        )
        link, mine = self.track_links(target)
        self.assertNotIn(".records.lock", path.read_text())
        self.upgrade(target, "--from", str(source_template("0.1.1")))
        self.assertIn("/.records.lock/\n", path.read_text())
        names = self.box.git(target, "ls-files")
        self.assertNotIn(link, names)
        self.assertIn(mine, names)
        self.assertTrue((target / link).is_symlink())
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        self.assertIn(link, self.box.git(target, "show", "--name-only", "--format=%s"))

    def check_changes_nothing(self, target, new):
        """`upgrade --check` names the release; returns the command that it says comes next."""
        before, head = tree_bytes(target), self.box.git(target, "rev-parse", "HEAD")
        done = self.upgrade(target, "--check", "--from", str(new))
        self.assertIn("installed v0.1.0; available v0.1.1 (source: local)", done.stdout)
        self.assertIn("Fixture release with one migration.", done.stdout)
        self.assertIn("local means a checkout", done.stdout)
        following = done.stdout.splitlines()[-1]
        command = [".ravdo/ravdo", "upgrade", "--from", str(new)]
        self.assertEqual(following, "next: " + shlex.join(command))
        self.assertEqual(tree_bytes(target), before)
        self.assertEqual(self.box.git(target, "rev-parse", "HEAD"), head)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        return shlex.split(following.removeprefix("next: "))

    def test_the_command_check_names_replaces_the_framework_and_keeps_project_files(self):
        target = self.installed()
        self.box.env["PYTHONDONTWRITEBYTECODE"] = "1"
        before = self.snapshot_project(target)
        new = self.source("0.1.1", migration=True)
        new = new.rename(new.with_name("release checkout"))
        done = self.box.run(self.check_changes_nothing(target, new), target)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("Fixture release with one migration.", done.stdout)
        self.assertIn("0001_fixture", done.stdout)
        self.assertEqual(self.commits(target)[0], "Upgrade ravdo v0.1.0 -> v0.1.1")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

        after = self.snapshot_project(target)
        self.assertEqual(after.pop("docs/migrated.txt"), b"migrated by 0001\n")
        self.assertEqual(after, before)
        self.assertIn("ravdo 0.1.1", (target / "AGENTS.md").read_text())
        self.assertEqual((target / "reports" / "migration-runs.log").read_text(), "0001\n")

        installed = sorted(
            p.relative_to(target / ".ravdo").as_posix()
            for p in (target / ".ravdo").rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.name != "lock.json"
        )
        shipped = sorted(
            p.relative_to(new / "framework").as_posix()
            for p in (new / "framework").rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        )
        self.assertEqual(installed, shipped)
        self.assertFalse((target / ".ravdo" / "examples/board/shell-board").exists())
        status = self.box.git(target, "show", "--name-status", "--format=", "HEAD")
        self.assertIn("D\t.ravdo/examples/board/shell-board", status)
        self.assertIn("A\t.ravdo/docs/process/new-in-0.1.1.md", status)
        self.assertTrue(self.box.git(target, "ls-files", "-s", ".ravdo/ravdo").startswith("100755"))

        lock = self.lock(target)
        self.assertEqual((lock["version"], lock["source"]), ("0.1.1", "local"))
        self.assertIn(".ravdo/migrations/0001_fixture.py", lock["files"])
        self.assertNotIn(".ravdo/examples/board/shell-board", lock["files"])

        again = self.upgrade(target, "--from", str(new))
        self.assertIn("up to date", again.stdout)
        self.assertEqual(self.commits(target)[0], "Upgrade ravdo v0.1.0 -> v0.1.1")
        self.assertEqual((target / "reports" / "migration-runs.log").read_text(), "0001\n")
        check = self.box.ravdo(target, "check", "--jobs", "2")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertIn(
            "Checks passed; not configured: lint, test.", check.stdout, check.stdout + check.stderr
        )
        self.assertNotIn("All checks passed.", check.stdout)

    def test_force_replaces_an_edited_managed_file_and_names_it(self):
        target = self.installed()
        edited = target / ".ravdo" / "templates" / "task.md"
        edited.write_text(edited.read_text() + "local tweak\n")
        self.box.git(target, "commit", "-qam", "Tweak the task template")
        new = source_template("0.1.1", migration=True)
        forced = self.upgrade(target, "--from", str(new), "--force")
        self.assertIn("replaced 1 locally edited managed file:", forced.stdout)
        self.assertIn("  .ravdo/templates/task.md", forced.stdout)
        self.assertIn("commit before the upgrade commit", forced.stdout)
        self.assertEqual(self.commits(target)[0], "Upgrade ravdo v0.1.0 -> v0.1.1")
        self.assertNotIn("local tweak", edited.read_text())

    def test_a_tag_from_a_git_url_is_shallow_cloned_and_the_url_is_remembered(self):
        target = self.installed()
        new = source_template("0.1.1", migration=True, tag=True)
        url = new.as_uri()
        self.upgrade(target, "--from", url, "--to", "v0.1.1")
        self.assertEqual(self.commits(target)[0], "Upgrade ravdo v0.1.0 -> v0.1.1")
        lock = self.lock(target)
        self.assertEqual(lock["source"], url)
        self.assertEqual(lock["source_commit"], self.box.git(new, "rev-parse", "HEAD").strip())
        # The lock remembers the url, so a later upgrade needs no --from.
        self.assertIn("up to date", self.upgrade(target, "--check").stdout)


@support.slow
class RefusedUpgradeTest(UpgradeTestCase):
    """One real command for each kind of refusal: by the installed side, by the target release for
    the state of the tree, and by it for a file that it could not read."""

    def refused(self, target, *args):
        """A refused upgrade changes no file and makes no commit."""
        self.box.env["PYTHONDONTWRITEBYTECODE"] = "1"
        before, commits = tree_bytes(target), self.commits(target)
        done = self.upgrade(target, *args, ok=False)
        self.assertEqual(tree_bytes(target), before)
        self.assertEqual(self.commits(target), commits)
        return done

    def test_without_a_source_it_asks_for_from(self):
        self.assert_refused(self.refused(self.installed()), "pass --from")

    def test_an_uncommitted_edit_of_a_managed_file_is_refused_for_both_reasons(self):
        target = self.installed()
        edited = target / ".ravdo/templates/task.md"
        edited.write_text(edited.read_text() + "local tweak\n")
        done = self.refused(target, "--from", str(source_template("0.1.1")))
        self.assert_refused(
            done,
            "uncommitted changes",
            "managed files differ from .ravdo/lock.json:\n  .ravdo/templates/task.md\n",
            "pass --force",
        )

    def test_a_directory_in_place_of_a_block_file_is_named_before_upgrade_writes(self):
        target = self.installed()
        path = target / "AGENTS.md"
        path.unlink()
        path.mkdir()
        (path / "keep.txt").write_text("keep\n")
        self.commit_all(target, "Directory at block path")
        done = self.refused(target, "--from", str(source_template("0.1.1")))
        self.assert_refused(done, "cannot read: AGENTS.md;", "nothing was written")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")


@support.slow
class PriceUpgradeTest(UpgradeTestCase):
    def test_applied_refresh_survives_two_upgrades_and_remains_the_report_price(self):
        target = self.installed()
        script = (
            "import sys, json; sys.path.insert(0, '.ravdo/lib'); "
            "from pathlib import Path; from ravdo import config, telemetry; "
            "pages = json.loads(sys.argv[1]); "
            "sys.exit(telemetry.main(['prices', '--apply'], config.load(Path.cwd()), "
            "fetch=pages.__getitem__))"
        )
        from ravdo.telemetry import prices

        pages = {url: fake_fetch()(url) for url in prices.PAGES.values()}
        done = self.box.run([sys.executable, "-c", script, json.dumps(pages)], target)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        local = target / ".ravdo/data/telemetry_prices.local.json"
        self.assertTrue(local.is_file(), done.stdout)
        refreshed = local.read_bytes()
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        doctor = self.box.ravdo(target, "doctor")
        self.assertEqual(doctor.returncode, 0, doctor.stdout + doctor.stderr)
        for version, flags in (("0.1.1", ()), ("0.1.2", ("--force",))):
            self.upgrade(target, "--from", str(source_template(version)), *flags)
            self.assertEqual(local.read_bytes(), refreshed)
            self.assertNotIn(".ravdo/data/telemetry_prices.local.json", self.lock(target)["files"])
            self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        db = target / "telemetry/attempts.jsonl"
        db.parent.mkdir(exist_ok=True)
        db.write_text(
            json.dumps(
                {"id": "synthetic", "model": "claude-birch-5-5", "tokens": {"input": 1000000}}
            )
            + "\n"
        )
        done = self.box.ravdo(target, "telemetry", "report", "--by", "model", "--json")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout)["model"][0]["cost_usd"], 2.0)

    def test_legacy_refresh_moves_to_an_override_and_the_new_seed_is_installed(self):
        target = self.installed()
        seed = target / ".ravdo/data/telemetry_prices.json"
        refreshed = json.dumps({"models": {"synthetic": {"input": 7.0}}}) + "\n"
        seed.write_text(refreshed)
        self.box.git(target, "commit", "-qam", "Legacy price refresh")
        new = self.source("0.1.1")
        shipped = '{"models": {"synthetic": {"input": 9.0}}}\n'
        (new / "framework/data/telemetry_prices.json").write_text(shipped)
        self.upgrade(target, "--from", str(new))
        self.assertEqual(
            (target / ".ravdo/data/telemetry_prices.local.json").read_text(), refreshed
        )
        self.assertEqual(seed.read_text(), shipped)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")


@support.slow
class AgentFilesTest(UpgradeTestCase):
    """The files of the agents a project names, and a CLAUDE.md that is not ravdo's."""

    def test_a_codex_only_project_keeps_its_own_claude_md_and_gets_no_claude_files(self):
        target = self.init_old("codexonly", "--agents", "codex", existing=False)
        self.assertFalse((target / "CLAUDE.md").exists())
        own = b"# Notes\r\n\r\n" + NOT_UTF8
        (target / "CLAUDE.md").write_bytes(own)
        self.commit_all(target)
        self.upgrade(target, "--from", str(source_template("0.1.1")))
        self.assertEqual((target / "CLAUDE.md").read_bytes(), own)
        self.assertFalse((target / ".ravdo/worker/claude-settings.json").exists())
        self.assertTrue((target / ".ravdo" / "worker" / "codex-worker.rules").is_file())
        self.assertIn("ravdo 0.1.1", (target / "AGENTS.md").read_text())
        self.assertEqual(self.lock(target)["version"], "0.1.1")
        self.assertEqual(self.commits(target)[0], "Upgrade ravdo v0.1.0 -> v0.1.1")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_a_linked_claude_md_stays_a_link_and_agents_md_gets_the_new_block(self):
        target = self.init_old("linked", "--agents", "codex", existing=False)
        link_entry_files(target, "forward")
        self.commit_all(target, "Link CLAUDE.md to AGENTS.md")
        self.upgrade(target, "--from", str(source_template("0.1.1")))
        text = (target / "AGENTS.md").read_text()
        for part in (*blocks.MD, "ravdo 0.1.1"):
            self.assertIn(part, text)
        self.assertEqual(os.readlink(target / "CLAUDE.md"), "AGENTS.md")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def sync(self, target, *agents):
        self.set_agents(target, *agents)
        self.box.git(target, "commit", "-qam", "Change agents")
        return self.upgrade(target, "--sync-agents", "--from", str(source_template("0.1.0")))

    def test_sync_removes_the_files_of_a_dropped_agent_and_adds_those_of_a_new_one(self):
        target = self.init_old("synced", "--yes")
        settings = target / ".ravdo" / "worker" / "claude-settings.json"
        self.sync(target, "codex")
        self.assertFalse((target / "CLAUDE.md").exists())
        self.assertFalse(settings.exists())
        self.assertTrue((target / ".ravdo" / "worker" / "codex-worker.rules").is_file())
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        done = self.sync(target, "claude", "codex")
        self.assertIn("synced agent files", done.stdout)
        self.assertTrue((target / "CLAUDE.md").is_file())
        self.assertTrue(settings.is_file())
        self.assertEqual(self.lock(target)["version"], "0.1.0")
        self.assertEqual(self.commits(target)[0], "Sync ravdo agent files (v0.1.0)")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")


class SelfModeTest(unittest.TestCase):
    def test_self_hosted_has_nothing_to_upgrade(self):
        out = io.StringIO()
        with contextlib.chdir(support.REPO), contextlib.redirect_stdout(out):
            rc = cli.main(["upgrade", "--check"])
        self.assertEqual(rc, 0)
        self.assertIn("self-hosted: nothing to upgrade", out.getvalue())


if __name__ == "__main__":
    unittest.main()
