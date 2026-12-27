"""e2e: `ravdo upgrade` moves an installed project from a v0.1.0 fixture to a v0.1.1 (INS-003).

Source trees and installed projects are built once per module and copied for each test (RV-337).
Every test that runs an upgrade through the CLI is `support.slow`, for `test --full`; the fast run
keeps the in-process refusal and the self-mode check (RV-350).
"""

import contextlib
import io
import json
import os
import re
import shlex
import shutil
import signal
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import support
import test_install
from ravdo import blocks, cli, config, init, install, record_links, upgrade
from test_install import (
    COMMITTED,
    NOT_UTF8,
    WITH_DISPOSITION,
    InstallTestCase,
    Sandbox,
    denied_read,
    tree_bytes,
)
from test_telemetry_prices import fake_fetch

MIGRATION = """VERSION = "0.1.1"


def apply(project):
    runs = project / "reports" / "migration-runs.log"
    runs.parent.mkdir(exist_ok=True)
    with runs.open("a") as fh:
        fh.write("0001\\n")
    marker = project / "docs" / "migrated.txt"
    if not marker.exists():
        marker.write_text("migrated by 0001\\n")
"""
CHANGELOG = (
    "# Changelog\n\n## 0.1.1\n\n- Fixture release with one migration.\n\n## 0.1.0\n\n- First.\n"
)
# Signals the upgrade when .git/signal names a signal and who gets it (this process runs the target
# release; its parent is the installed side that handed over).
SIGNALING_MIGRATION = """import os
import signal
import time

VERSION = "0.1.1"


def apply(project):
    (project / "docs" / "migrated.txt").write_text("migrated by 0001\\n")
    order = project / ".git" / "signal"
    if order.is_file():
        name, *receivers = order.read_text().split()
        for who in receivers:
            os.kill(os.getppid() if who == "parent" else os.getpid(), getattr(signal, name))
        time.sleep(5)
"""
PRICES = ".ravdo/data/telemetry_prices.local.json"


def files(target):
    """tree_bytes without directories: git tracks none, and its clean also removes empty ones. Nor
    Python's caches: an upgrade replaces .ravdo/, and git ignores them."""
    return {
        path: data
        for path, data in tree_bytes(target).items()
        if data is not None and "/__pycache__/" not in path
    }


BLOCK = re.compile(r"(<!-- ravdo:begin -->|# ravdo:begin).*?(<!-- ravdo:end -->|# ravdo:end)", re.S)
DROPPED = "framework/examples/board/shell-board"
ADDED = "framework/docs/process/new-in-0.1.1.md"


def copy_tree(src: Path, dest: Path) -> Path:
    shutil.copytree(src, dest, symlinks=True)
    return dest


def source_template(version, migration=False, tag=False) -> Path:
    """A ravdo checkout (framework/ and scaffold/) at `version`, built once."""

    def build(src):
        for part in ("framework", "scaffold"):
            skip = shutil.ignore_patterns("__pycache__", "*.pyc")
            shutil.copytree(support.REPO / part, src / part, symlinks=True, ignore=skip)
        (src / "framework" / "VERSION").write_text(version + "\n")
        if migration:
            (src / "framework" / "migrations").mkdir(exist_ok=True)
            (src / "framework" / "migrations" / "0001_fixture.py").write_text(MIGRATION)
            (src / "framework" / "CHANGELOG.md").write_text(CHANGELOG)
            (src / DROPPED).unlink()
            (src / ADDED).write_text("# New in 0.1.1\n")
        if tag:
            box = Sandbox()  # its git identity, for the tagged commit
            box.git(src, "init", "-q")
            box.git(src, "add", "-A")
            box.git(src, "commit", "-q", "-m", f"Release v{version}")
            box.git(src, "tag", f"v{version}")
            box.cleanup()
            with (src / ".git/info/exclude").open("a") as fh:
                fh.write("__pycache__/\n")
        support.precompile(src / "framework")

    return support.template(("source", version, migration, tag), build)


class UpgradeTestCase(InstallTestCase):
    def source(self, version, *, migration=False, tag=False):
        """A ravdo checkout at `version`, a copy of the one built once, to change freely."""
        return copy_tree(source_template(version, migration, tag), self.box.base / f"src-{version}")

    def init_old(self, name, *flags, existing=True):
        """`init` of the 0.1.0 checkout into `name` under the sandbox (a new directory, or an
        existing repo), a copy of the project made once."""

        def build(path):
            box = Sandbox()
            old = source_template("0.1.0")
            target = box.existing_repo(name) if existing else box.base / name
            done = box.run(
                [str(old / "framework" / "ravdo"), "init", str(target), *COMMITTED, *flags],
                box.base,
            )
            assert done.returncode == 0, done.stdout + done.stderr
            support.precompile(target / ".ravdo")
            shutil.copytree(target, path, symlinks=True)
            box.cleanup()

        return copy_tree(
            support.template(("init", name, flags, existing), build), self.box.base / name
        )

    def installed(self):
        """An existing repo with ravdo v0.1.0 installed from a fixture checkout."""
        self.source("0.1.0")  # the checkout some tests name in --from
        return self.init_old("existing", "--yes")

    def upgrade(self, target, *args, ok=True):
        done = self.box.ravdo(target, "upgrade", *args)
        if ok is not None:
            self.assertEqual(done.returncode == 0, ok, done.stdout + done.stderr)
        return done

    def track_links(self, root):
        """Commit a record link, as v0.5.1 did, and a real file beside it."""
        link = "backlog/decisions/decision-adr-1 - A.md"
        mine = "backlog/decisions/decision-1 - mine.md"
        (root / link).parent.mkdir(parents=True, exist_ok=True)
        (root / link).symlink_to("../../docs/records/README.md")
        (root / mine).write_text("mine\n")
        self.box.git(root, "add", "-A")
        self.box.git(root, "commit", "-qm", "As v0.5.1 left it")
        return link, mine

    def snapshot(self, target):
        """Tracked project bytes, with .ravdo/ and the managed block bodies left out."""
        out = {}
        for rel in self.box.git(target, "ls-files").splitlines():
            if rel.startswith(".ravdo/"):
                continue
            data = (target / rel).read_bytes()
            if rel in ("AGENTS.md", "CLAUDE.md", ".gitignore"):
                data = BLOCK.sub("BLOCK", data.decode()).encode()
            out[rel] = data
        return out

    def lock(self, target):
        return json.loads((target / ".ravdo" / "lock.json").read_text())


@support.slow
class UpgradeIndexRepairTest(UpgradeTestCase):
    hook = test_install.FailedInitTest.hook
    repair_index = test_install.FailedInitTest.repair_index

    def prepare(self, sync):
        target = self.installed()
        if sync:
            path = target / "ravdo.toml"
            path.write_text(re.sub(r"(?m)^agents = .*$", 'agents = ["codex"]', path.read_text()))
            self.box.git(target, "commit", "-qam", "Change agents")
            source = self.box.base / "src-0.1.0"
            flags = ["--sync-agents"]
            subject = "Sync ravdo agent files (v0.1.0)"
        else:
            source = self.source("0.1.1", migration=True)
            flags = []
            subject = "Upgrade ravdo v0.1.0 -> v0.1.1"
        return target, ["--from", str(source), *flags], subject

    def check_repair(self, sync):
        target, flags, subject = self.prepare(sync)
        self.hook(
            target,
            "post-commit",
            'echo "staged by hook" >> README.md\n'
            "env -u GIT_INDEX_FILE git add README.md\n"
            'touch "$(git rev-parse --git-dir)/index.lock"',
        )
        done = self.upgrade(target, *flags, ok=False)
        self.assertIn("git --literal-pathspecs reset failed", done.stderr)
        self.assertIn("commit was made and is kept", done.stderr)
        self.assertIn("git status", done.stderr)
        self.assertNotIn("nothing was committed", done.stderr)
        self.assertNotIn("clean -fd", done.stderr)
        self.assertEqual(self.commits(target)[0], subject)
        (target / ".git" / "index.lock").unlink()
        self.repair_index(target, done)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "M  README.md\n")
        self.assertIn("staged by hook", self.box.git(target, "show", ":README.md"))

    def test_upgrade_repair_keeps_hook_staged_changes(self):
        self.check_repair(False)

    def test_sync_agents_repair_keeps_hook_staged_changes(self):
        self.check_repair(True)

    def test_repair_listing_failure_preserves_original_error(self):
        target, flags, subject = self.prepare(False)
        self.hook(
            target,
            "post-commit",
            'd="$(git rev-parse --git-dir)"\nmkdir "$d/ravdo-install-paths"\ntouch "$d/index.lock"',
        )
        done = self.upgrade(target, *flags, ok=False)
        self.assertIn("could not name the command", done.stderr)
        self.assertIn("git --literal-pathspecs reset failed", done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(self.commits(target)[0], subject)

    def test_refused_commit_does_not_name_an_index_repair(self):
        target, flags, _ = self.prepare(False)
        before = self.commits(target)
        self.hook(target, "pre-commit", "exit 1")
        done = self.upgrade(target, *flags, ok=False)
        self.assertIn("git commit", done.stderr)
        self.assertNotIn("commit was made and is kept", done.stderr)
        self.assertNotIn("git --literal-pathspecs reset", done.stderr)
        self.assertEqual(self.commits(target), before)


class SignalingProjectCase(UpgradeTestCase):
    """A project and a release whose migration can signal the upgrade."""

    def setUp(self):
        super().setUp()
        self.box.env["PYTHONDONTWRITEBYTECODE"] = "1"  # do not count Python's import caches
        scratch = self.box.base / "tmp"
        scratch.mkdir()
        self.box.env["TMPDIR"] = str(scratch)

    def project(self):
        """A committed install with a local price override and a rule that ignores a file the
        new release adds, and a release whose migration can signal the upgrade."""
        target = self.installed()
        with (target / ".gitignore").open("a") as fh:
            fh.write("new-in-*\n")
        self.box.git(target, "commit", "-qam", "Ignore some names")
        (target / PRICES).write_text('{"models": {}}\n')
        new = self.source("0.1.1", migration=True)
        (new / "framework" / "migrations" / "0001_fixture.py").write_text(SIGNALING_MIGRATION)
        return target, new


@support.slow
class InterruptedUpgradeTest(SignalingProjectCase):
    """An upgrade ended by a signal before its commit says how to restore the tree (INS-026)."""

    hook = test_install.FailedInitTest.hook
    repair_index = test_install.FailedInitTest.repair_index

    def interrupted(self, target, name, *args):
        """upgrade through the installed ravdo, with `name` at its default disposition."""
        command = [str(target / ".ravdo" / "ravdo"), "upgrade", *args]
        done = self.box.run(
            [sys.executable, "-c", WITH_DISPOSITION, name, "SIG_DFL", *command], target
        )
        output = done.stdout + done.stderr
        self.assertEqual(done.returncode, 128 + getattr(signal, name), output)
        self.assertNotIn("Traceback", output)
        stop = "Ctrl-C" if name == "SIGINT" else name
        self.assertIn(f"upgrade stopped by {stop}", done.stderr)
        self.assertEqual(list((self.box.base / "tmp").iterdir()), [])
        return done

    def restore(self, target, done):
        """Run the command upgrade printed, from outside the target, as pasted into a shell."""
        self.assertIn("nothing was committed", done.stderr)
        self.assertNotIn("commit was made", done.stderr)
        commands = [x.strip() for x in done.stderr.splitlines() if x.startswith("  git ")]
        self.assertEqual(len(commands), 1, done.stderr)
        restored = self.box.run(["sh", "-c", commands[0]], self.box.base)
        self.assertEqual(restored.returncode, 0, restored.stderr)

    def check_restores(self, name, *receivers):
        target, new = self.project()
        before, commits = files(target), self.commits(target)
        (target / ".git" / "signal").write_text(" ".join([name, *receivers]))
        done = self.interrupted(target, name, "--from", str(new))
        self.assertNotEqual(files(target), before)  # nothing is restored automatically
        self.restore(target, done)
        self.assertEqual(files(target), before)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        self.assertEqual(self.commits(target), commits)
        doctor = self.box.ravdo(target, "doctor")
        self.assertEqual(doctor.returncode, 0, doctor.stdout + doctor.stderr)
        (target / ".git" / "signal").unlink()
        self.upgrade(target, "--from", str(new))
        self.assertEqual(self.commits(target)[0], "Upgrade ravdo v0.1.0 -> v0.1.1")

    def test_sigterm_to_the_target_release(self):
        self.check_restores("SIGTERM", "target")

    def test_sigterm_to_the_installed_side_alone_reaches_the_target_release(self):
        self.check_restores("SIGTERM", "parent")

    def test_sighup_to_both(self):
        self.check_restores("SIGHUP", "parent", "target")

    def test_ctrl_c_reaches_both(self):
        self.check_restores("SIGINT", "parent", "target")

    def signal_upgrade(self, name):
        """A hook line that signals the upgrade: the parent of the git that runs the hook."""
        return f'kill -{name[3:]} $(ps -o ppid= -p "$PPID"); sleep 2'

    def test_a_signal_during_the_commit_prints_how_to_restore(self):
        target, new = self.project()
        before, commits = files(target), self.commits(target)
        hook = self.hook(target, "pre-commit", self.signal_upgrade("SIGTERM") + "; exit 1")
        done = self.interrupted(target, "SIGTERM", "--from", str(new))
        self.restore(target, done)
        self.assertEqual(files(target), before)
        self.assertEqual(self.commits(target), commits)
        hook.unlink()

    def check_kept(self, name, subject, *args):
        target, new = self.project()
        if "--sync-agents" in args:
            path = target / "ravdo.toml"
            path.write_text(re.sub(r"(?m)^agents = .*$", 'agents = ["codex"]', path.read_text()))
            self.box.git(target, "commit", "-qam", "Change agents")
            new = self.box.base / "src-0.1.0"
        self.hook(target, "post-commit", self.signal_upgrade(name))
        done = self.interrupted(target, name, "--from", str(new), *args)
        self.assertIn("commit was made and is kept", done.stderr)
        self.assertNotIn("nothing was committed", done.stderr)
        self.assertNotIn("restore", done.stderr)
        self.assertNotIn("clean -fd", done.stderr)
        self.assertEqual(self.commits(target)[0], subject)
        self.repair_index(target, done)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        self.assertEqual((target / PRICES).read_text(), '{"models": {}}\n')

    def test_ctrl_c_after_the_commit_keeps_it_and_names_the_index_repair(self):
        self.check_kept("SIGINT", "Upgrade ravdo v0.1.0 -> v0.1.1")

    def test_sigterm_after_the_sync_agents_commit_keeps_it(self):
        self.check_kept("SIGTERM", "Sync ravdo agent files (v0.1.0)", "--sync-agents")

    def interrupt_in_process(self, target, step, error):
        """Raise `error` from `step` of an upgrade to this checkout, run in this process."""
        err = io.StringIO()
        with patch.object(install, step, side_effect=error), contextlib.redirect_stderr(err):
            try:
                rc = upgrade.main(config.load(target), [])
            except (KeyboardInterrupt, install.Terminated) as raised:  # would end the test run
                self.fail(f"upgrade let {type(raised).__name__} through")
        return SimpleNamespace(returncode=rc, stderr=err.getvalue())

    def test_an_interrupted_copy_keeps_the_local_prices(self):
        target, _ = self.project()
        before = files(target)
        done = self.interrupt_in_process(target, "copy_framework", KeyboardInterrupt)
        self.assertEqual(done.returncode, 130, done.stderr)
        self.assertEqual((target / PRICES).read_text(), '{"models": {}}\n')
        self.restore(target, done)
        self.assertEqual(files(target), before)

    def test_an_interrupted_legacy_price_move_leaves_no_override(self):
        target = self.installed()
        (target / ".ravdo/data/telemetry_prices.json").write_text('{"models": {"old": {}}}\n')
        self.box.git(target, "commit", "-qam", "Legacy price refresh")
        before = files(target)
        stop = install.Terminated(signal.SIGTERM)
        done = self.interrupt_in_process(target, "commit", stop)
        self.assertEqual(done.returncode, 128 + signal.SIGTERM, done.stderr)
        self.assertFalse((target / PRICES).exists())
        self.restore(target, done)
        self.assertEqual(files(target), before)


class FailedUpgradeTest(SignalingProjectCase):
    """Failures before the commit print the same usable restore as interruptions (INS-031)."""

    hook = test_install.FailedInitTest.hook
    restore = InterruptedUpgradeTest.restore

    def check_failure(self, kind):
        target, new = self.project()
        before, commits = files(target), self.commits(target)
        migration = new / "framework/migrations/0001_fixture.py"
        if kind == "malformed":
            migration.write_text('VERSION = "0.1.1"\n')
        elif kind == "migration":
            migration.write_text(
                SIGNALING_MIGRATION + '\n    raise RuntimeError("fixture failure")\n'
            )
        elif kind == "commit":
            self.hook(target, "pre-commit", "exit 1")
        if kind == "write":
            err = io.StringIO()
            with (
                patch.object(
                    install, "copy_framework", side_effect=OSError("fixture write failed")
                ),
                contextlib.redirect_stderr(err),
            ):
                rc = upgrade.main(config.load(target), [])
            done = SimpleNamespace(returncode=rc, stderr=err.getvalue())
        else:
            done = self.upgrade(target, "--from", str(new), ok=False)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertTrue(upgrade.marker_path(target).is_file())
        self.assertNotEqual(files(target), before)
        self.restore(target, done)
        self.assertEqual(files(target), before)
        self.assertEqual(self.commits(target), commits)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        self.assertFalse(upgrade.marker_path(target).exists())

    @support.slow
    def test_malformed_migration_prints_restore(self):
        self.check_failure("malformed")

    @support.slow
    def test_migration_exception_prints_restore(self):
        self.check_failure("migration")

    @support.slow
    def test_file_write_failure_prints_restore_and_keeps_prices(self):
        self.check_failure("write")

    @support.slow
    def test_rejected_commit_prints_restore(self):
        self.check_failure("commit")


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
        self.upgrade(target, "--from", str(self.source("0.1.1")))
        self.assertIn("/.records.lock/\n", path.read_text())
        names = self.box.git(target, "ls-files")
        self.assertNotIn(link, names)
        self.assertIn(mine, names)
        self.assertTrue((target / link).is_symlink())
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        self.assertIn(link, self.box.git(target, "show", "--name-only", "--format=%s"))

    def test_upgrade_replaces_framework_runs_migration_once_and_keeps_project_files(self):
        target = self.installed()
        before = self.snapshot(target)
        new = self.source("0.1.1", migration=True)
        done = self.upgrade(target, "--from", str(new))
        self.assertIn("Fixture release with one migration.", done.stdout)
        self.assertIn("0001_fixture", done.stdout)
        self.assertEqual(self.commits(target)[0], "Upgrade ravdo v0.1.0 -> v0.1.1")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

        after = self.snapshot(target)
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

    def test_edited_managed_file_blocks_the_upgrade_until_force(self):
        target = self.installed()
        new = self.source("0.1.1", migration=True)
        edited = target / ".ravdo" / "templates" / "task.md"
        edited.write_text(edited.read_text() + "local tweak\n")
        self.box.git(target, "commit", "-qam", "Tweak the task template")

        refused = self.upgrade(target, "--from", str(new), ok=False)
        self.assertIn(".ravdo/templates/task.md", refused.stderr)
        self.assertIn("--force", refused.stderr)
        self.assertEqual(self.commits(target)[0], "Tweak the task template")
        self.assertEqual(self.lock(target)["version"], "0.1.0")

        forced = self.upgrade(target, "--from", str(new), "--force")
        self.assertIn("replaced 1 locally edited managed file:", forced.stdout)
        self.assertIn("  .ravdo/templates/task.md", forced.stdout)
        self.assertIn("commit before the upgrade commit", forced.stdout)
        self.assertEqual(self.commits(target)[0], "Upgrade ravdo v0.1.0 -> v0.1.1")
        self.assertNotIn("local tweak", edited.read_text())

    def test_dirty_tree_is_refused(self):
        target = self.installed()
        new = self.source("0.1.1", migration=True)
        (target / "README.md").write_text("# changed\n")
        refused = self.upgrade(target, "--from", str(new), "--force", ok=False)
        self.assertIn("uncommitted changes", refused.stderr)
        self.assertEqual(self.lock(target)["version"], "0.1.0")

    def test_dirty_managed_edit_reports_both_blockers_with_the_check_wording(self):
        target = self.installed()
        new = self.source("0.1.1")
        edited = target / ".ravdo/templates/task.md"
        edited.write_text(edited.read_text() + "local tweak\n")
        before = self.box.git(target, "rev-parse", "HEAD")
        check = self.upgrade(target, "--check", "--from", str(new))
        refused = self.upgrade(target, "--from", str(new), ok=False)
        diagnostic = (
            "managed files differ from .ravdo/lock.json:\n  .ravdo/templates/task.md\n"
            "move local changes out of .ravdo/ (plugins go in .ravdo-plugins/), "
            "or pass --force to replace them"
        )
        self.assertIn(diagnostic, check.stdout)
        self.assertIn(diagnostic, refused.stderr)
        self.assertIn("uncommitted changes", refused.stderr)
        self.assertEqual(self.box.git(target, "rev-parse", "HEAD"), before)
        self.assertEqual(self.lock(target)["version"], "0.1.0")
        self.box.git(target, "commit", "-qam", "Tweak template")
        self.assertIn(diagnostic, self.upgrade(target, "--from", str(new), ok=False).stderr)

    def test_check_reports_and_changes_nothing(self):
        target = self.installed()
        new = self.source("0.1.1", migration=True)
        new = new.rename(new.with_name("release checkout"))
        head = self.box.git(target, "rev-parse", "HEAD")
        before = {
            p: p.read_bytes()
            for p in target.rglob("*")
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
        }
        done = self.upgrade(target, "--check", "--from", str(new))
        self.assertIn("v0.1.0", done.stdout)
        self.assertIn("v0.1.1", done.stdout)
        self.assertIn("Fixture release with one migration.", done.stdout)
        self.assertIn("source: local", done.stdout)
        self.assertIn("local means a checkout", done.stdout)
        self.assertEqual(
            done.stdout.splitlines()[-1],
            "next: " + shlex.join([".ravdo/ravdo", "upgrade", "--from", str(new)]),
        )
        after = {
            p: p.read_bytes()
            for p in target.rglob("*")
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
        }
        self.assertEqual(after, before)
        self.assertEqual(self.box.git(target, "rev-parse", "HEAD"), head)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        applied = self.box.run(shlex.split(done.stdout.splitlines()[-1][len("next: ") :]), target)
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        self.assertEqual(self.lock(target)["version"], "0.1.1")

    def test_tag_from_a_git_url_is_shallow_cloned(self):
        target = self.installed()
        new = self.source("0.1.1", migration=True, tag=True)
        url = new.as_uri()
        self.upgrade(target, "--from", url, "--to", "v0.1.1")
        self.assertEqual(self.commits(target)[0], "Upgrade ravdo v0.1.0 -> v0.1.1")
        lock = self.lock(target)
        self.assertEqual(lock["source"], url)
        self.assertEqual(lock["source_commit"], self.box.git(new, "rev-parse", "HEAD").strip())
        # The lock remembers the url, so a later upgrade needs no --from.
        self.assertIn("up to date", self.upgrade(target, "--check").stdout)

    def test_check_next_command_preserves_source_tag_and_force(self):
        target = self.installed()
        new = self.source("0.1.1", tag=True)
        args = ["--from", new.as_uri(), "--to", "v0.1.1", "--force"]
        done = self.upgrade(target, "--check", *args)
        command = done.stdout.splitlines()[-1].removeprefix("next: ")
        self.assertEqual(shlex.split(command), [".ravdo/ravdo", "upgrade", *args])
        applied = self.box.run(shlex.split(command), target)
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        self.assertEqual(self.lock(target)["version"], "0.1.1")

    def test_unknown_tag_lists_available_tags_without_git_error(self):
        target = self.installed()
        new = self.source("0.1.1", tag=True)
        self.box.git(new, "tag", "v0.1.2")
        before = self.box.git(target, "rev-parse", "HEAD")
        refused = self.upgrade(target, "--from", new.as_uri(), "--to", "9.9.9", ok=False)
        self.assertIn(f"tag v9.9.9 not found at {new.as_uri()}", refused.stderr)
        self.assertIn("available tags: v0.1.1, v0.1.2", refused.stderr)
        for raw in ("git clone", "Remote branch", "ravdo-upgrade-", "Traceback"):
            self.assertNotIn(raw, refused.stderr)
        self.assertEqual(self.box.git(target, "rev-parse", "HEAD"), before)
        self.assertEqual(self.lock(target)["version"], "0.1.0")

        self.box.git(new, "tag", "-d", "v0.1.1", "v0.1.2")
        empty = self.upgrade(target, "--from", str(new), "--to", "v9.9.9", ok=False)
        self.assertIn(f"tag v9.9.9 not found at {new}", empty.stderr)
        self.assertIn("available tags: none", empty.stderr)

    def test_without_to_the_highest_of_several_tags_is_installed(self):
        target = self.installed()
        src = self.source("0.1.1", migration=True, tag=True)
        (src / "framework" / "VERSION").write_text("0.1.2\n")
        self.box.git(src, "commit", "-q", "-am", "Release v0.1.2")
        self.box.git(src, "tag", "v0.1.2")
        self.assertEqual(self.box.git(src, "tag", "--list").split(), ["v0.1.1", "v0.1.2"])
        self.upgrade(target, "--from", src.as_uri())
        self.assertEqual(self.commits(target)[0], "Upgrade ravdo v0.1.0 -> v0.1.2")
        self.assertEqual((target / ".ravdo" / "VERSION").read_text().strip(), "0.1.2")
        self.assertEqual(
            self.lock(target)["source_commit"],
            self.box.git(src, "rev-parse", "v0.1.2^{commit}").strip(),
        )

    def test_malformed_migration_is_refused_without_a_commit(self):
        target = self.installed()
        new = self.source("0.1.1", migration=True)
        (new / "framework" / "migrations" / "0001_fixture.py").write_text('VERSION = "0.1.1"\n')
        refused = self.upgrade(target, "--from", str(new), ok=False)
        self.assertIn("migration failed", refused.stderr)
        self.assertNotIn("Traceback", refused.stderr)
        self.assertEqual(self.commits(target)[0], "Install ravdo v0.1.0")

    def test_older_target_is_refused(self):
        target = self.installed()
        older = self.source("0.0.9")
        refused = self.upgrade(target, "--from", str(older), ok=False)
        self.assertIn("older", refused.stderr)

    def test_without_a_source_it_asks_for_from(self):
        target = self.installed()
        refused = self.upgrade(target, ok=False)
        self.assertIn("--from", refused.stderr)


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
            self.upgrade(target, "--from", str(self.source(version)), *flags)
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

    def test_legacy_refresh_moves_to_an_override(self):
        target = self.installed()
        seed = target / ".ravdo/data/telemetry_prices.json"
        refreshed = json.dumps({"models": {"synthetic": {"input": 7.0}}}) + "\n"
        seed.write_text(refreshed)
        self.box.git(target, "commit", "-qam", "Legacy price refresh")
        new = self.source("0.1.1")
        self.upgrade(target, "--from", str(new))
        self.assertEqual(
            (target / ".ravdo/data/telemetry_prices.local.json").read_text(), refreshed
        )
        self.assertEqual(
            seed.read_bytes(), (new / "framework/data/telemetry_prices.json").read_bytes()
        )
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_seed_updates_normally_and_release_local_prices_are_never_installed(self):
        old = self.source("0.1.0")
        local_rel = ".ravdo/data/telemetry_prices.local.json"
        (old / "framework/data/telemetry_prices.local.json").write_text('{"models": {}}')
        target = self.box.existing_repo()
        done = self.box.run(
            [str(old / "framework/ravdo"), "init", str(target), *COMMITTED, "--yes"],
            self.box.base,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertFalse((target / local_rel).exists())
        new = self.source("0.1.1")
        seed = '{"models": {"synthetic": {"input": 9.0}}}\n'
        (new / "framework/data/telemetry_prices.json").write_text(seed)
        self.upgrade(target, "--from", str(new))
        self.assertEqual((target / ".ravdo/data/telemetry_prices.json").read_text(), seed)
        self.assertFalse((target / local_rel).exists())


@support.slow
class AgentFilesTest(UpgradeTestCase):
    def test_upgrade_keeps_a_codex_only_install_free_of_claude_files(self):
        target = self.init_old("codexonly", "--agents", "codex", existing=False)
        self.upgrade(target, "--from", str(self.source("0.1.1")))
        for rel in ("CLAUDE.md", ".ravdo/worker/claude-settings.json"):
            self.assertFalse((target / rel).exists(), rel)
        self.assertTrue((target / ".ravdo" / "worker" / "codex-worker.rules").is_file())
        self.assertIn("ravdo 0.1.1", (target / "AGENTS.md").read_text())
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")


@support.slow
class SyncAgentsTest(UpgradeTestCase):
    def install(self, agents):
        old = self.source("0.1.0")
        return self.init_old("synced", "--agents", agents, existing=False), old

    def set_agents(self, target, agents):
        toml = target / "ravdo.toml"
        text = re.sub(r"(?m)^agents = .*$", f"agents = {json.dumps(agents)}", toml.read_text())
        toml.write_text(text)
        self.box.git(target, "commit", "-qam", "Change agents")

    def test_sync_adds_the_files_of_a_newly_selected_agent(self):
        target, old = self.install("codex")
        self.set_agents(target, ["claude", "codex"])
        done = self.upgrade(target, "--sync-agents", "--from", str(old))
        self.assertIn("synced agent files", done.stdout)
        self.assertTrue((target / "CLAUDE.md").is_file())
        self.assertTrue((target / ".ravdo" / "worker" / "claude-settings.json").is_file())
        self.assertEqual(self.lock(target)["version"], "0.1.0")
        self.assertEqual(self.commits(target)[0], "Sync ravdo agent files (v0.1.0)")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_sync_removes_the_files_and_block_of_a_dropped_agent(self):
        target, old = self.install("claude,codex")
        self.set_agents(target, ["codex"])
        self.upgrade(target, "--sync-agents", "--from", str(old))
        self.assertFalse((target / "CLAUDE.md").exists())
        self.assertFalse((target / ".ravdo" / "worker" / "claude-settings.json").exists())
        self.assertTrue((target / ".ravdo" / "worker" / "codex-worker.rules").is_file())
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_a_claude_md_with_project_text_keeps_it_when_the_block_goes(self):
        target, old = self.install("claude")
        claude = target / "CLAUDE.md"
        own = b"# CLAUDE.md\r\n\r\nMy own rule.\r\n\r\n"
        managed = claude.read_text().split("\n\n", 1)[1].replace("\n", "\r\n").encode()
        below = b"\r\nAnother rule without a final newline."
        claude.write_bytes(own + managed + below)
        self.box.git(target, "commit", "-qam", "Add a project rule")
        self.set_agents(target, ["codex"])
        self.upgrade(target, "--sync-agents", "--from", str(old))
        self.assertEqual(claude.read_bytes(), own + below)

    def test_plain_upgrade_still_says_up_to_date(self):
        target, old = self.install("codex")
        done = self.upgrade(target, "--from", str(old))
        self.assertIn("up to date", done.stdout)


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


class UnreadableUpgradeTest(UpgradeTestCase):
    @support.slow
    def test_directory_is_named_before_upgrade_writes(self):
        target = self.installed()
        new = str(self.source("0.1.1"))
        path = target / "AGENTS.md"
        path.unlink()
        path.mkdir()
        (path / "keep.txt").write_text("keep\n")
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-qm", "Directory at block path")
        head = self.box.git(target, "rev-parse", "HEAD")
        before = tree_bytes(target)
        self.box.env["PYTHONDONTWRITEBYTECODE"] = "1"  # do not count Python's import caches
        done = self.upgrade(target, "--from", new, ok=False)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertIn("cannot read: AGENTS.md;", done.stderr)
        self.assertIn("nothing was written", done.stderr)
        self.assertEqual(tree_bytes(target), before)
        self.assertEqual(self.box.git(target, "rev-parse", "HEAD"), head)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_permission_error_is_named_before_upgrade_writes(self):
        target = self.installed()
        head = self.box.git(target, "rev-parse", "HEAD")
        before = tree_bytes(target)
        err = io.StringIO()
        with denied_read(target / "AGENTS.md"), contextlib.redirect_stderr(err):
            rc = upgrade.main(config.load(target), [])
        self.assertEqual(rc, 1)
        self.assertIn("cannot read: AGENTS.md;", err.getvalue())
        self.assertIn("nothing was written", err.getvalue())
        self.assertEqual(tree_bytes(target), before)
        self.assertEqual(self.box.git(target, "rev-parse", "HEAD"), head)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")


@support.slow
class NotUtf8UpgradeTest(UpgradeTestCase):
    """A block file that is not UTF-8 stops upgrade before it writes (CORE-082)."""

    def assert_refused(self, target, name, *args):
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "Latin-1 file")
        head = self.box.git(target, "rev-parse", "HEAD")
        data = (target / name).read_bytes()
        done = self.upgrade(target, *args, ok=False)
        output = done.stdout + done.stderr
        self.assertEqual(done.returncode, 1, output)
        self.assertNotIn("Traceback", output)
        self.assertIn(f"not UTF-8: {name};", done.stderr)
        self.assertEqual((target / name).read_bytes(), data)
        self.assertEqual(self.box.git(target, "rev-parse", "HEAD"), head)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_a_release_upgrade_names_the_file_and_leaves_the_tree_unchanged(self):
        target = self.installed()
        new = str(self.source("0.1.1"))
        for name in ("AGENTS.md", "CLAUDE.md", ".gitignore"):
            with self.subTest(name=name):
                path = target / name
                good = path.read_bytes()
                path.write_bytes(good + NOT_UTF8)
                self.assert_refused(target, name, "--from", new)
                self.assertEqual(self.lock(target)["version"], "0.1.0")
                path.write_bytes(good)
                self.box.git(target, "commit", "-qam", "UTF-8 again")

    def test_sync_agents_checks_the_claude_md_it_would_remove_the_block_from(self):
        target = self.installed()
        toml = target / "ravdo.toml"
        text, count = re.subn(r"(?m)^agents = .*$", 'agents = ["codex"]', toml.read_text())
        self.assertEqual(count, 1)
        toml.write_text(text)
        path = target / "CLAUDE.md"
        path.write_bytes(path.read_bytes() + NOT_UTF8)
        old = str(self.box.base / "src-0.1.0")
        self.assert_refused(target, "CLAUDE.md", "--sync-agents", "--from", old)
        self.assertTrue((target / ".ravdo" / "worker" / "claude-settings.json").is_file())


@support.slow
class NoBlockClaudeMdTest(UpgradeTestCase):
    """Without claude, a CLAUDE.md with no ravdo block is the project's own (CORE-084)."""

    OWN = b"# Notes\r\n\r\n" + NOT_UTF8

    def install(self, agents):
        old = self.source("0.1.0")
        return self.init_old("noblock", "--agents", agents, existing=False), old

    def commit_all(self, target):
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "Project change")

    def test_a_release_upgrade_leaves_a_non_utf8_claude_md_byte_identical(self):
        target, _ = self.install("codex")
        (target / "CLAUDE.md").write_bytes(self.OWN)
        self.commit_all(target)
        self.upgrade(target, "--from", str(self.source("0.1.1")))
        self.assertEqual((target / "CLAUDE.md").read_bytes(), self.OWN)
        self.assertEqual(self.lock(target)["version"], "0.1.1")
        self.assertEqual(self.commits(target)[0], "Upgrade ravdo v0.1.0 -> v0.1.1")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_sync_agents_drops_claude_beside_a_non_utf8_claude_md_without_a_block(self):
        target, old = self.install("claude,codex")
        (target / "CLAUDE.md").write_bytes(self.OWN)
        toml = target / "ravdo.toml"
        text, count = re.subn(r"(?m)^agents = .*$", 'agents = ["codex"]', toml.read_text())
        self.assertEqual(count, 1)
        toml.write_text(text)
        self.commit_all(target)
        self.upgrade(target, "--sync-agents", "--from", str(old))
        self.assertEqual((target / "CLAUDE.md").read_bytes(), self.OWN)
        self.assertFalse((target / ".ravdo" / "worker" / "claude-settings.json").exists())
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_a_claude_md_that_may_hold_a_block_or_cannot_be_read_still_stops_upgrade(self):
        target, _ = self.install("codex")
        new = str(self.source("0.1.1"))
        path = target / "CLAUDE.md"
        managed = "<!-- ravdo:begin -->\nold\n<!-- ravdo:end -->\n"
        cases = {
            "Latin-1 with a block": (managed.encode() + NOT_UTF8, "not UTF-8: CLAUDE.md;"),
            "UTF-16 with a block": (managed.encode("utf-16"), "not UTF-8: CLAUDE.md;"),
            "directory": (None, "cannot read: CLAUDE.md;"),
        }
        for label, (data, message) in cases.items():
            with self.subTest(label):
                if data is None:
                    path.unlink()
                    path.mkdir()
                    (path / "keep.txt").write_text("keep\n")
                else:
                    path.write_bytes(data)
                self.commit_all(target)
                head = self.box.git(target, "rev-parse", "HEAD")
                done = self.upgrade(target, "--from", new, ok=False)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn(message, done.stderr)
                self.assertEqual(self.box.git(target, "rev-parse", "HEAD"), head)
                self.assertEqual(self.box.git(target, "status", "--porcelain"), "")


@support.slow
class LinkedClaudeMdTest(UpgradeTestCase):
    """Without claude, a CLAUDE.md that is AGENTS.md itself keeps the AGENTS.md block (INS-028)."""

    def install(self, agents):
        old = self.source("0.1.0")
        target = self.init_old("linked", "--agents", agents, existing=False)
        (target / "CLAUDE.md").unlink(missing_ok=True)
        (target / "CLAUDE.md").symlink_to("AGENTS.md")
        return target, old

    def commit_all(self, target):
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "Link CLAUDE.md to AGENTS.md")

    def assert_linked(self, target):
        claude = target / "CLAUDE.md"
        self.assertTrue(claude.is_symlink())
        self.assertEqual(os.readlink(claude), "AGENTS.md")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def check_with_claude(self, sync):
        old = self.source("0.1.0")
        source = old if sync else self.source("0.1.1")
        for kind in ("forward", "reverse", "hard"):
            with self.subTest(link=kind):
                target = self.init_old(kind, "--agents", "claude")
                test_install.link_entry_files(target, kind)
                # Repair the block that older versions wrote through the link, too.
                (target / "AGENTS.md").write_text("# mine\n\n" + blocks.block(blocks.MD, "stale"))
                self.commit_all(target)
                flags = ["--sync-agents"] if sync else []
                self.upgrade(target, *flags, "--from", str(source))
                agents, claude = target / "AGENTS.md", target / "CLAUDE.md"
                text = agents.read_text()
                self.assertIn("## Working agreements", text)
                self.assertIn("ravdo 0.1.0" if sync else "ravdo 0.1.1", text)
                self.assertTrue(text.startswith("# mine\n\n"))
                self.assertEqual(text.count(blocks.MD[0]), 1)
                self.assertTrue(claude.samefile(agents))
                if kind != "hard":
                    link = agents if kind == "reverse" else claude
                    self.assertTrue(link.is_symlink())
                self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_release_with_claude_keeps_the_agents_block(self):
        self.check_with_claude(sync=False)

    def test_sync_with_claude_keeps_the_agents_block(self):
        self.check_with_claude(sync=True)

    def test_a_release_upgrade_refreshes_the_agents_block_and_keeps_the_link(self):
        target, _ = self.install("codex")
        self.commit_all(target)
        self.upgrade(target, "--from", str(self.source("0.1.1")))
        text = (target / "AGENTS.md").read_text()
        for part in (*blocks.MD, "ravdo 0.1.1"):
            self.assertIn(part, text)
        self.assert_linked(target)

    def test_an_agents_md_that_is_only_the_block_keeps_the_link(self):
        target, _ = self.install("codex")
        path = target / "AGENTS.md"
        text = path.read_text()
        start, end = text.index(blocks.MD[0]), text.index(blocks.MD[1]) + len(blocks.MD[1])
        path.write_text(text[start:end] + "\n")
        self.commit_all(target)
        self.upgrade(target, "--from", str(self.source("0.1.1")))
        self.assertIn("ravdo 0.1.1", path.read_text())
        self.assert_linked(target)

    def test_an_agents_md_that_links_to_claude_md_keeps_its_block(self):
        target, _ = self.install("codex")
        agents, claude = target / "AGENTS.md", target / "CLAUDE.md"
        claude.unlink()
        agents.rename(claude)
        agents.symlink_to("CLAUDE.md")
        self.commit_all(target)
        self.upgrade(target, "--from", str(self.source("0.1.1")))
        self.assertIn("ravdo 0.1.1", claude.read_text())
        self.assertEqual(os.readlink(agents), "CLAUDE.md")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_sync_agents_dropping_claude_keeps_the_agents_block_and_the_link(self):
        target, old = self.install("claude,codex")
        toml = target / "ravdo.toml"
        text, count = re.subn(r"(?m)^agents = .*$", 'agents = ["codex"]', toml.read_text())
        self.assertEqual(count, 1)
        toml.write_text(text)
        self.commit_all(target)
        before = (target / "AGENTS.md").read_bytes()
        self.upgrade(target, "--sync-agents", "--from", str(old))
        self.assertEqual((target / "AGENTS.md").read_bytes(), before)
        self.assertIn(blocks.MD[0].encode(), before)
        self.assertFalse((target / ".ravdo" / "worker" / "claude-settings.json").exists())
        self.assert_linked(target)


class SelfModeTest(unittest.TestCase):
    def test_self_hosted_has_nothing_to_upgrade(self):
        out = io.StringIO()
        with contextlib.chdir(support.REPO), contextlib.redirect_stdout(out):
            rc = cli.main(["upgrade", "--check"])
        self.assertEqual(rc, 0)
        self.assertIn("self-hosted: nothing to upgrade", out.getvalue())


@support.slow
class UnfinishedUpgradeTest(SignalingProjectCase):
    """An upgrade that stopped with no visible output is named by the next upgrade and doctor
    (INS-030)."""

    def killed(self):
        """A project whose upgrade the target release's SIGKILL ended before its commit."""
        target, new = self.project()
        (target / ".git" / "signal").write_text("SIGKILL target")
        done = self.box.ravdo(target, "upgrade", "--from", str(new))
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn("upgrade stopped by", done.stderr)  # nothing was said
        (target / ".git" / "signal").unlink()
        return target, new

    def hint(self, text):
        lines = [x.strip().removeprefix("fix:").strip() for x in text.splitlines()]
        commands = [x for x in lines if x.startswith("git ")]
        self.assertEqual(len(commands), 1, text)
        self.assertIn("earlier upgrade stopped", text)
        return commands[0]

    def test_the_next_upgrade_names_the_restore_command(self):
        target, new = self.killed()
        before = self.box.git(target, "status", "--porcelain")
        self.assertNotEqual(before, "")
        done = self.box.run(
            [str(new / "framework" / "ravdo"), "upgrade", "--from", str(new)], target
        )
        self.assertNotEqual(done.returncode, 0)
        command = self.hint(done.stderr + done.stdout)
        self.assertEqual(self.box.run(["sh", "-c", command], self.box.base).returncode, 0)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_doctor_names_the_restore_command(self):
        target, new = self.killed()
        done = self.box.run([str(new / "framework" / "ravdo"), "doctor", "--offline"], target)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        command = self.hint(done.stdout)
        self.assertEqual(self.box.run(["sh", "-c", command], self.box.base).returncode, 0)

    def test_a_restored_or_committed_tree_has_no_hint(self):
        target, new = self.killed()
        self.assertNotEqual(upgrade.unfinished_upgrade(target), "")
        done = self.box.run(["sh", "-c", upgrade.unfinished_upgrade(target)], self.box.base)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        self.assertEqual(upgrade.unfinished_upgrade(target), "")
        (target / "stray.txt").write_text("x\n")  # dirty again, but not by an upgrade
        self.assertEqual(upgrade.unfinished_upgrade(target), "")

    def test_a_finished_upgrade_leaves_no_marker(self):
        target, new = self.project()
        self.upgrade(target, "--from", str(new))
        self.assertFalse(upgrade.marker_path(target).exists())


if __name__ == "__main__":
    unittest.main()
