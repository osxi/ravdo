"""Upgrades that a signal, a hook or an error stops: what they leave and the commands they print.

Real commands, except where a test has to raise from inside a step. The project and the killed
upgrade that the tests start from are built once and copied (RV-431).
"""

import contextlib
import io
import signal
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import support
from ravdo import config, install, upgrade
from test_install import WITH_DISPOSITION, Sandbox
from upgrade_cases import (
    PRICES,
    SIGNALING_MIGRATION,
    UpgradeTestCase,
    copy_tree,
    files,
    project_template,
    source_template,
)

RELEASE_MIGRATION = "framework/migrations/0001_fixture.py"


@support.slow
class UpgradeIndexRepairTest(UpgradeTestCase):
    def prepare(self, sync):
        target = self.installed()
        if sync:
            self.set_agents(target, "codex")
            self.box.git(target, "commit", "-qam", "Change agents")
            source = source_template("0.1.0")
            flags = ["--sync-agents"]
            subject = "Sync ravdo agent files (v0.1.0)"
        else:
            source = source_template("0.1.1", migration=True)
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


def signaling_release(at: Path) -> None:
    """A 0.1.1 whose migration can signal the upgrade."""
    copy_tree(source_template("0.1.1", migration=True), at)
    (at / RELEASE_MIGRATION).write_text(SIGNALING_MIGRATION)


def ignoring_project(at: Path) -> None:
    """A committed install with a local price override and a rule that ignores a file the new
    release adds."""
    copy_tree(project_template("--yes"), at)
    with (at / ".gitignore").open("a") as fh:
        fh.write("new-in-*\n")
    box = Sandbox()
    box.git(at, "commit", "-qam", "Ignore some names")
    box.cleanup()
    (at / PRICES).write_text('{"models": {}}\n')


def killed_project(at: Path) -> None:
    """ignoring_project after the target release's SIGKILL ended its upgrade before the commit."""
    copy_tree(support.template(("ignoring project",), ignoring_project), at)
    release = support.template(("signaling release",), signaling_release)
    (at / ".git" / "signal").write_text("SIGKILL target")
    box = Sandbox()
    done = box.ravdo(at, "upgrade", "--from", str(release))
    assert done.returncode, done.stdout + done.stderr
    assert "upgrade stopped by" not in done.stderr, done.stderr  # nothing was said
    box.cleanup()
    (at / ".git" / "signal").unlink()


class SignalingProjectCase(UpgradeTestCase):
    """A project and a release whose migration can signal the upgrade."""

    def setUp(self):
        super().setUp()
        self.box.env["PYTHONDONTWRITEBYTECODE"] = "1"  # do not count Python's import caches
        scratch = self.box.base / "tmp"
        scratch.mkdir()
        self.box.env["TMPDIR"] = str(scratch)

    def project(self, build=ignoring_project, name="ignoring project"):
        """A copy of the project that `build` makes, and the signaling release to read only."""
        target = copy_tree(support.template((name,), build), self.box.base / "existing")
        return target, support.template(("signaling release",), signaling_release)


@support.slow
class InterruptedUpgradeTest(SignalingProjectCase):
    """An upgrade ended by a signal before its commit says how to restore the tree (INS-026)."""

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
            self.set_agents(target, "codex")
            self.box.git(target, "commit", "-qam", "Change agents")
            new = source_template("0.1.0")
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

    restore = InterruptedUpgradeTest.restore

    def release_with(self, migration):
        """The signaling release with another text for its migration."""
        new = support.template(("signaling release",), signaling_release)
        release = copy_tree(new, self.box.base / "failing-release")
        (release / RELEASE_MIGRATION).write_text(migration)
        return release

    def check_failure(self, upgrade_fails):
        """`upgrade_fails(target, release)` runs an upgrade that fails after its first write."""
        target, new = self.project()
        before, commits = files(target), self.commits(target)
        done = upgrade_fails(target, new)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertTrue(upgrade.marker_path(target).is_file())
        self.assertNotEqual(files(target), before)
        self.restore(target, done)
        self.assertEqual(files(target), before)
        self.assertEqual(self.commits(target), commits)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        self.assertFalse(upgrade.marker_path(target).exists())
        return done

    def failed_migration(self, text):
        release = self.release_with(text)
        done = self.check_failure(
            lambda target, _: self.upgrade(target, "--from", str(release), ok=False)
        )
        self.assertIn("migration failed", done.stderr)

    @support.slow
    def test_malformed_migration_prints_restore(self):
        self.failed_migration('VERSION = "0.1.1"\n')

    @support.slow
    def test_migration_exception_prints_restore(self):
        self.failed_migration(SIGNALING_MIGRATION + '\n    raise RuntimeError("fixture failure")\n')

    @support.slow
    def test_file_write_failure_prints_restore_and_keeps_prices(self):
        def fails_to_write(target, _):
            err = io.StringIO()
            failure = OSError("fixture write failed")
            with (
                patch.object(install, "copy_framework", side_effect=failure),
                contextlib.redirect_stderr(err),
            ):
                rc = upgrade.main(config.load(target), [])
            return SimpleNamespace(returncode=rc, stderr=err.getvalue())

        self.check_failure(fails_to_write)

    @support.slow
    def test_rejected_commit_prints_restore(self):
        def rejected(target, new):
            self.hook(target, "pre-commit", "exit 1")
            return self.upgrade(target, "--from", str(new), ok=False)

        self.check_failure(rejected)


@support.slow
class UnfinishedUpgradeTest(SignalingProjectCase):
    """An upgrade that stopped with no visible output is named by the next upgrade and doctor
    (INS-030)."""

    def killed(self):
        return self.project(killed_project, "killed project")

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
        target, _ = self.killed()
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
