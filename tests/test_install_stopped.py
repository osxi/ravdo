"""Installs that fail or that a signal stops: what `init` undoes and names (INS-021, INS-023).

Every init here is the real command. The steps it is made of, `Undo` and `stop_git`, have tests of
their own that are quick; the others are `support.slow`.
"""

import contextlib
import io
import os
import shutil
import signal
import subprocess
import sys
import unittest
from unittest.mock import Mock, call, patch

import support
from ravdo import install
from test_install import (
    COMMITTED,
    GITCONFIG,
    SOURCE_CLI,
    SUBJECT,
    WITH_DISPOSITION,
    InstallTestCase,
)

HALF_BOARD = """#!{python}
import sys

sys.path.insert(0, {lib!r})
from ravdo.board_sdk import Board, Failure, serve


class HalfBoard(Board):
    name = "half-board"

    def list_tasks(self, drafts=False):
        return []

    def get_task(self, task_id):
        raise Failure("no such task")

    def create_task(self, payload):
        raise Failure("read-only board")

    def update_status(self, task_id, status):
        raise Failure("read-only board")

    def init(self, name, prefix):
        (self.root / "README.md").write_text("rewritten by the board\\n")
        (self.root / "boards" / "deep").mkdir(parents=True)
        (self.root / "boards" / "deep" / "new.txt").write_text("new\\n")
        raise Failure("board init broke")


serve(HalfBoard)
"""


# A `git` whose `commit` holds a lock file that only a catchable signal lets it remove.
LOCKING_GIT = """#!/bin/sh
if [ "$1" = commit ] && [ ! -e "{pid_file}.done" ]; then
  : > "{pid_file}.done"
  trap 'sleep {trap_delay}; rm -f .git/held.lock; kill $!; exit 143' TERM
  : > .git/held.lock
  sleep 30 &
  kill -TERM "$(cat "{pid_file}")"
  wait $!
  exit 1
fi
exec "{git}" "$@"
"""

SIGNALING_BOARD = """#!{python}
import os
import signal
import sys
import time
from pathlib import Path

sys.path.insert(0, {lib!r})
from ravdo.board_sdk import Board, Failure, serve


class SignalingBoard(Board):
    name = "signaling-board"

    def list_tasks(self, drafts=False):
        return []

    def get_task(self, task_id):
        return {{}}

    def create_task(self, payload):
        return {{}}

    def update_status(self, task_id, status):
        return {{}}

    def init(self, name, prefix):
        (self.root / "README.md").write_text("rewritten by the board\\n")
        Path({pid_file!r}).write_text(str(os.getppid()))
        if {send!r}:
            os.kill(os.getppid(), getattr(signal, {send!r}))
            time.sleep({wait})
        if {fail!r}:
            raise Failure("board init broke")
        return []


serve(SignalingBoard)
"""

# The lock-removal integration fixture tests graceful cleanup, not the production deadline.
# Give its shell trap (including external sleep/rm/kill commands) room under parallel load.
# stop_git's real deadline and escalation are tested separately without a scheduler race.
WITH_GIT_STOP_WAIT = """
import sys
sys.path.insert(0, sys.argv.pop(1))
from ravdo import install
from ravdo.cli import main
install.GIT_STOP_WAIT = 30
sys.exit(main(sys.argv[1:]))
"""

# install.git is signaled after its git holds a lock and before Popen has returned to it.
SIGNAL_WHILE_GIT_STARTS = """
import os, signal, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, sys.argv[1])
from ravdo import install


class SignaledOnStart(subprocess.Popen):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        while not Path("ready").exists():
            time.sleep(0.01)
        os.kill(os.getpid(), signal.SIGTERM)


signal.signal(signal.SIGTERM, signal.SIG_DFL)
subprocess.Popen = SignaledOnStart
with install.termination_raises():
    try:
        install.git(Path.cwd(), "commit")
    except install.Terminated:
        print("terminated")
"""

SLOW_LOCKING_GIT = """#!/bin/sh
trap 'rm -f held.lock; kill $!; exit 143' TERM
: > held.lock
sleep 5 &
: > ready
wait $!
"""


@support.slow
class FailedInitTest(InstallTestCase):
    """A failed init leaves nothing that blocks a retry (INS-021)."""

    def no_identity(self):
        """Make `git commit` fail; returns a function that gives the identity back."""
        (self.box.base / "gitconfig").write_text("[user]\n\tuseConfigOnly = true\n")
        return lambda: (self.box.base / "gitconfig").write_text(GITCONFIG)

    def snapshot(self, target):
        """Every path under target with its link target or bytes (None for a directory)."""
        out = {}
        for path in target.rglob("*"):
            rel = path.relative_to(target)
            if rel.parts[0] == ".git":
                continue
            if path.is_symlink():
                out[rel.as_posix()] = os.readlink(path)
            else:
                out[rel.as_posix()] = None if path.is_dir() else path.read_bytes()
        return out

    def assert_failed(self, done, *messages):
        output = done.stdout + done.stderr
        self.assertNotEqual(done.returncode, 0, output)
        for message in messages:
            self.assertIn(message, done.stderr)

    def test_refused_commit_leaves_an_existing_repo_as_it_was_and_a_retry_succeeds(self):
        target = self.box.existing_repo()
        before = self.snapshot(target)
        hook = self.hook(target, "pre-commit", "echo hook says no >&2; exit 1")
        done = self.box.install(target)
        self.assert_failed(done, "hook says no", "removed what this init wrote")
        self.assertFalse((target / ".ravdo").exists())
        self.assertFalse((target / "ravdo.toml").exists())
        self.assertEqual(self.snapshot(target), before)
        self.assertEqual(self.box.git(target, "status", "--porcelain", "--ignored"), "")
        self.assertEqual(self.commits(target), ["First commit"])
        hook.unlink()
        self.install_ok(target)
        self.assert_installed(target, before=1)

    def test_an_error_before_the_commit_restores_what_the_board_changed(self):
        target = self.box.existing_repo()
        board = self.box.base / "ravdo-board-half"
        lib = str(support.REPO / "framework" / "lib")
        board.write_text(HALF_BOARD.format(python=sys.executable, lib=lib))
        board.chmod(0o755)
        before = self.snapshot(target)
        done = self.box.install(target, "--board-backend", str(board))
        self.assert_failed(done, "board init broke")
        self.assertEqual(self.snapshot(target), before)
        self.assertEqual(self.box.git(target, "status", "--porcelain", "--ignored"), "")
        self.install_ok(target)

    def test_missing_directory_is_removed_again_and_a_retry_treats_it_as_new(self):
        target = self.box.base / "brand" / "new"
        give_back = self.no_identity()
        self.assert_failed(self.box.install(target), "git commit")
        self.assertFalse((self.box.base / "brand").exists())
        give_back()
        self.install_ok(target)
        self.assert_installed(target)
        tasks = " ".join(p.read_text() for p in (target / "backlog/tasks").glob("*.md"))
        self.assertNotIn("[EN-001]", tasks)

    def test_empty_directory_is_left_empty(self):
        target = self.box.base / "empty"
        target.mkdir()
        self.no_identity()
        self.assert_failed(self.box.install(target), "git commit")
        self.assertEqual(list(target.iterdir()), [])

    def test_plain_directory_gets_its_files_back_and_loses_the_new_repo(self):
        target = self.box.base / "plain"
        (target / "docs").mkdir(parents=True)
        (target / "assets").mkdir()
        (target / "AGENTS.md").write_bytes(b"# mine\r\nno final newline")
        (target / "CLAUDE.md").symlink_to("AGENTS.md")
        (target / ".gitignore").write_bytes(b"build/\n")
        (target / ".gitattributes").write_bytes(b"*.bin binary\n")
        (target / "build").mkdir()
        (target / "build" / "out.txt").write_text("ignored\n")
        before = self.snapshot(target)
        give_back = self.no_identity()
        self.assert_failed(self.box.install(target), "git commit")
        self.assertEqual(self.snapshot(target), before)
        self.assertFalse((target / ".git").exists())
        give_back()
        self.install_ok(target)

    def test_allow_dirty_failure_keeps_the_users_changes_and_the_hooks_files(self):
        target = self.box.existing_repo()
        (target / "README.md").write_text("# demo app\nstaged change\n")
        self.box.git(target, "add", "README.md")
        (target / "README.md").write_text("# demo app\nunstaged change\n")
        (target / "notes.txt").write_text("untracked notes\n")
        before = self.snapshot(target)
        status = self.box.git(target, "status", "--porcelain")
        self.hook(target, "pre-commit", "echo ran > hook.log; exit 1")
        self.assert_failed(self.box.install(target, "--allow-dirty"), "git commit")
        self.assertEqual((target / "hook.log").read_text(), "ran\n")
        (target / "hook.log").unlink()
        self.assertEqual(self.snapshot(target), before)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), status)
        self.assertIn("staged change", self.box.git(target, "show", ":README.md"))

    @unittest.skipIf(os.geteuid() == 0, "root ignores the read-only directory the hook sets")
    def test_what_cannot_be_removed_is_named_and_the_first_error_still_reported(self):
        target = self.box.existing_repo()
        locked = target / "docs" / "process"
        self.addCleanup(lambda: locked.is_dir() and locked.chmod(0o755))
        self.hook(target, "pre-commit", "chmod a-w docs/process; echo hook says no >&2; exit 1")
        done = self.box.install(target)
        self.assert_failed(
            done,
            "could not undo docs/process/charter.md",
            "clean up what is named above",
            "hook says no",
        )
        self.assertNotIn("so it can run again", done.stderr)
        self.assertFalse((target / ".ravdo").exists())
        self.assertFalse((target / "ravdo.toml").exists())

    def test_a_failure_after_the_commit_keeps_the_committed_install(self):
        target = self.box.existing_repo()
        self.hook(target, "post-commit", 'touch "$(git rev-parse --git-dir)/index.lock"')
        done = self.box.install(target)
        self.assert_failed(done, "git --literal-pathspecs reset")
        self.assertNotIn("removed what this init wrote", done.stderr)
        self.assertEqual(self.commits(target), [SUBJECT, "First commit"])
        self.assertTrue((target / ".ravdo" / "ravdo").is_file())
        self.assertTrue((target / "ravdo.toml").is_file())

    def test_the_named_command_repairs_the_index_and_keeps_staged_changes(self):
        target = self.box.existing_repo("it's an app")  # the command has to quote the path
        (target / "README.md").write_text("# demo app\nstaged change\n")
        self.box.git(target, "add", "README.md")
        lock = target / ".git" / "index.lock"
        self.hook(target, "post-commit", 'touch "$(git rev-parse --git-dir)/index.lock"')
        done = self.box.install(target, "--allow-dirty")
        self.assert_failed(done, "the install commit was made and is kept", "git status")
        self.assertIn("D  ravdo.toml", self.box.git(target, "status", "--porcelain"))
        lock.unlink()
        self.repair_index(target, done)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "M  README.md\n")
        self.assertIn("staged change", self.box.git(target, "show", ":README.md"))

    def test_a_repair_that_cannot_be_named_leaves_the_first_error_reported(self):
        target = self.box.existing_repo()
        script = 'd="$(git rev-parse --git-dir)"; mkdir "$d/ravdo-install-paths"; '
        self.hook(target, "post-commit", script + 'touch "$d/index.lock"')
        done = self.box.install(target)
        self.assert_failed(
            done, "could not name the command", "git --literal-pathspecs reset failed"
        )
        self.assertNotIn("Traceback", done.stderr)


class UndoTest(InstallTestCase):
    """What a failed init puts back, without running one (the rollbacks themselves are slow)."""

    def test_it_puts_back_the_block_files_and_removes_only_what_init_wrote(self):
        target = self.box.existing_repo()
        undo = install.Undo(target, ["AGENTS.md", "CLAUDE.md"])
        undo.head = install.head_commit(target)
        undo.before = install.changed_paths(target)
        (target / ".ravdo").mkdir()
        (target / ".ravdo" / "ravdo").write_text("installed\n")
        (target / "ravdo.toml").write_text("[ravdo]\n")
        (target / "AGENTS.md").write_text("# rewritten by init\n")
        (target / "CLAUDE.md").write_text("# written by init\n")
        (target / "docs").mkdir()
        (target / "docs" / "new.md").write_text("written by init\n")
        with contextlib.redirect_stderr(io.StringIO()) as err:
            undo.run()
        self.assertIn("removed what this init wrote", err.getvalue())
        self.assertEqual(
            sorted(p.name for p in target.iterdir()), [".git", "AGENTS.md", "README.md"]
        )
        self.assertEqual((target / "AGENTS.md").read_text(), "# mine\n\nKeep the widgets tidy.\n")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_the_ignored_record_views_go_even_when_the_commit_fails(self):
        target = self.box.existing_repo()
        undo = install.Undo(target, [])
        undo.head = install.head_commit(target)
        undo.before = install.changed_paths(target)
        undo.created = set()
        (target / "reports" / "records").mkdir(parents=True)
        (target / "reports" / "records" / "decision-cdr-1.md").write_text("# view\n")
        (target / "backlog" / "decisions").mkdir(parents=True)
        link = target / "backlog" / "decisions" / "decision-cdr-1 - A.md"
        link.symlink_to("../../reports/records/decision-cdr-1.md")
        (target / "hook.log").write_text("not the install's\n")
        with contextlib.redirect_stderr(io.StringIO()):
            undo.run()
        self.assertFalse((target / "reports").exists())
        self.assertFalse((target / "backlog").exists())
        self.assertTrue((target / "hook.log").is_file())


class StopGitTest(unittest.TestCase):
    def test_stopping_git_waits_for_cleanup_with_the_production_limit(self):
        proc = Mock()
        install.stop_git(proc)
        self.assertEqual(proc.mock_calls, [call.terminate(), call.wait(install.GIT_STOP_WAIT)])

    def test_stopping_git_waits_as_long_as_a_changed_limit_says(self):
        proc, changed = Mock(), install.GIT_STOP_WAIT + 25
        with patch.object(install, "GIT_STOP_WAIT", changed):
            install.stop_git(proc)
        self.assertEqual(proc.mock_calls, [call.terminate(), call.wait(changed)])

    def test_stopping_git_kills_it_when_the_production_limit_expires(self):
        proc = Mock()
        proc.wait.side_effect = subprocess.TimeoutExpired("git", install.GIT_STOP_WAIT)
        install.stop_git(proc)
        self.assertEqual(
            proc.mock_calls, [call.terminate(), call.wait(install.GIT_STOP_WAIT), call.kill()]
        )


@support.slow
class TerminatedInitTest(InstallTestCase):
    """An init ended by SIGTERM or SIGHUP leaves nothing that blocks a retry (INS-023)."""

    snapshot = FailedInitTest.snapshot

    def board(self, send="", wait=10, fail=False):
        """A board whose `init` records ravdo's pid and, with `send`, signals ravdo."""
        path = self.box.base / "ravdo-board-signaling"
        text = SIGNALING_BOARD.format(
            python=sys.executable,
            lib=str(support.REPO / "framework" / "lib"),
            pid_file=str(self.box.base / "ravdo.pid"),
            send=send,
            wait=wait,
            fail=fail,
        )
        path.write_text(text)
        path.chmod(0o755)
        return str(path)

    def signal_ravdo(self, name):
        """A hook line that signals the running init (its pid comes from the board)."""
        return f'kill -{name[3:]} "$(cat "{self.box.base / "ravdo.pid"}")"'

    def init_with(self, name, disposition, target, board, *, fixture_wait=False):
        """init, started with the signal `name` set to `disposition` whatever the runner has."""
        command = [str(SOURCE_CLI), "init", str(target), *COMMITTED, "--board-backend", board]
        if fixture_wait:
            command = [
                sys.executable,
                "-c",
                WITH_GIT_STOP_WAIT,
                str(support.REPO / "framework" / "lib"),
                *command[1:],
            ]
        return self.box.run(
            [sys.executable, "-c", WITH_DISPOSITION, name, disposition, *command], self.box.base
        )

    def assert_stopped(self, done, name):
        output = done.stdout + done.stderr
        self.assertEqual(done.returncode, 128 + getattr(signal, name), output)
        self.assertIn(f"init stopped by {name}", done.stderr)
        self.assertNotIn("Traceback", output)

    def test_a_signal_after_the_copy_removes_the_install_and_a_retry_succeeds(self):
        for name in ("SIGTERM", "SIGHUP"):
            with self.subTest(signal=name):
                target = self.box.existing_repo(name.lower())
                before = self.snapshot(target)
                done = self.init_with(name, "SIG_DFL", target, self.board(send=name))
                self.assertFalse((target / ".ravdo").exists(), done.stderr)
                self.assertFalse((target / "ravdo.toml").exists(), done.stderr)
                self.assert_stopped(done, name)
                self.assertIn("removed what this init wrote", done.stderr)
                self.assertEqual(self.snapshot(target), before)
                self.assertEqual(self.box.git(target, "status", "--porcelain", "--ignored"), "")
                self.install_ok(target)
                self.assert_installed(target, before=1)

    def test_a_signal_during_the_commit_removes_the_install(self):
        target = self.box.existing_repo()
        before = self.snapshot(target)
        script = f"{self.signal_ravdo('SIGTERM')}; sleep 2; exit 1"
        hook = self.hook(target, "pre-commit", script)
        done = self.init_with("SIGTERM", "SIG_DFL", target, self.board())
        self.assert_stopped(done, "SIGTERM")
        self.assertEqual(self.snapshot(target), before)
        self.assertEqual(self.commits(target), ["First commit"])
        hook.unlink()
        self.install_ok(target)

    def test_a_signal_after_the_commit_names_the_index_repair(self):
        target = self.box.existing_repo()
        self.hook(target, "post-commit", f"{self.signal_ravdo('SIGTERM')}; sleep 2")
        done = self.init_with("SIGTERM", "SIG_DFL", target, self.board())
        self.assert_stopped(done, "SIGTERM")
        self.assertEqual(self.commits(target), [SUBJECT, "First commit"])
        self.assertIn("D  ravdo.toml", self.box.git(target, "status", "--porcelain"))
        self.repair_index(target, done)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def stopped_git_removes_locks(self, trap_delay=0):
        target = self.box.existing_repo()
        shim = self.box.base / "bin" / "git"
        shim.parent.mkdir()
        pid_file = self.box.base / "ravdo.pid"
        shim.write_text(
            LOCKING_GIT.format(pid_file=pid_file, git=shutil.which("git"), trap_delay=trap_delay)
        )
        shim.chmod(0o755)
        board = self.board()
        self.box.env["PATH"] = f"{shim.parent}{os.pathsep}{self.box.env['PATH']}"
        done = self.init_with("SIGTERM", "SIG_DFL", target, board, fixture_wait=True)
        self.assert_stopped(done, "SIGTERM")
        self.assertEqual(list((target / ".git").rglob("*.lock")), [])

    def test_a_stopped_git_gets_to_remove_its_locks(self):
        self.stopped_git_removes_locks()

    @support.slow
    def test_a_stopped_git_with_a_delayed_trap_gets_to_remove_its_locks(self):
        self.stopped_git_removes_locks(trap_delay=1)

    def test_a_signal_while_git_starts_still_stops_that_git(self):
        shim = self.box.base / "bin" / "git"
        shim.parent.mkdir()
        shim.write_text(SLOW_LOCKING_GIT)
        shim.chmod(0o755)
        self.box.env["PATH"] = f"{shim.parent}{os.pathsep}{self.box.env['PATH']}"
        lib = str(support.REPO / "framework" / "lib")
        command = [sys.executable, "-c", SIGNAL_WHILE_GIT_STARTS, lib]
        done = self.box.run(command, self.box.base)
        self.assertEqual(done.stdout, "terminated\n", done.stderr)
        self.assertFalse((self.box.base / "held.lock").exists())

    def test_a_second_signal_does_not_cut_the_cleanup_short(self):
        target = self.box.existing_repo()
        before = self.snapshot(target)
        # The cleanup restores the board's README.md edit with `git checkout`, which runs this.
        script = f"echo ran >> .git/second-signal; {self.signal_ravdo('SIGTERM')}; sleep 1"
        self.hook(target, "post-checkout", script)
        done = self.init_with("SIGTERM", "SIG_DFL", target, self.board(send="SIGTERM"))
        self.assertTrue((target / ".git" / "second-signal").is_file(), done.stderr)
        self.assert_stopped(done, "SIGTERM")
        self.assertIn("removed what this init wrote", done.stderr)
        self.assertEqual(self.snapshot(target), before)

    def test_a_signal_during_the_cleanup_of_a_failure_does_not_cut_it_short(self):
        target = self.box.existing_repo()
        before = self.snapshot(target)
        script = f"echo ran >> .git/late-signal; {self.signal_ravdo('SIGHUP')}; sleep 1"
        self.hook(target, "post-checkout", script)
        done = self.init_with("SIGHUP", "SIG_DFL", target, self.board(fail=True))
        self.assertTrue((target / ".git" / "late-signal").is_file(), done.stderr)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("board init broke", done.stderr)
        self.assertIn("removed what this init wrote", done.stderr)
        self.assertEqual(self.snapshot(target), before)

    def test_an_ignored_signal_stays_ignored(self):
        target = self.box.base / "nohup"
        done = self.init_with("SIGHUP", "SIG_IGN", target, self.board(send="SIGHUP", wait=1))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((target / "ravdo.toml").is_file())


if __name__ == "__main__":
    unittest.main()
