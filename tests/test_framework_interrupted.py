"""A `framework pin|commit` that is killed is finished or undone by the two commands (CDR-0055).

The projects, and what kills a switch at a step, are in test_framework_switch.py. The steps of
`commit` are in test_framework_interrupted_commit.py, so that the runner does both at once.
"""

import contextlib
import os
import runpy
import shutil
import signal
import subprocess
import sys
import unittest
from collections.abc import Callable, Iterator
from pathlib import Path
from unittest.mock import patch

import support
import test_framework_switch as here
from ravdo import config, framework, install, pinned, workflow
from support import slow
from test_install import in_this_process

Ravdo = Callable[..., subprocess.CompletedProcess]
LAST_BEFORE_THE_COMMIT, FIRST_AFTER_IT = "commit", "reset"
FIXED_DATES = {
    "GIT_AUTHOR_DATE": "2026-01-02T03:04:05Z",
    "GIT_COMMITTER_DATE": "2026-01-02T03:04:05Z",
}


@contextlib.contextmanager
def steps_seen(before_step: Callable[[str], None]) -> Iterator[None]:
    """Inside, `before_step` is called with the name of each step of a switch before the step. They
    are those that test_framework_switch.KILLED counts, in the same order."""
    put, commit, git = workflow.put, install.commit, install.git

    def seen_put(path, new):
        before_step(f"{'put' if new else 'remove'} {path.name}")
        return put(path, new)

    def seen_commit(*args, **options):
        before_step(LAST_BEFORE_THE_COMMIT)
        return commit(*args, **options)

    def seen_git(root, *args, **options):
        if "reset" in args:
            before_step(FIRST_AFTER_IT)
        return git(root, *args, **options)

    with (
        patch.object(workflow, "put", seen_put),
        patch.object(install, "commit", seen_commit),
        patch.object(install, "git", seen_git),
    ):
        yield


def run_entry() -> int:
    """The exit status of the entry file that sys.argv names, run as Python runs a script."""
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    except SystemExit as stop:
        if isinstance(stop.code, str):
            print(stop.code, file=sys.stderr)
            return 1
        return stop.code or 0
    return 0


class EveryStepBase(here.Base):
    def settled(self) -> None:
        """Nothing of a switch is left, and the files are what git or the pin says."""
        self.clean(self.code)
        with patch.dict(os.environ, self.env, clear=True):
            self.assertFalse(pinned.switch_marker(self.code).exists())
            if pinned.is_pinned(self.code):
                found = pinned.entry.checksum(pinned.entry.entries(self.code / ".ravdo"))
                self.assertEqual(found, pinned.read(self.code)["sha256"])
            else:
                self.assertEqual(pinned.strays(self.code), ([], []))
                self.assertEqual(list((self.code / ".ravdo").glob("*.local.*")), [])

    def every_step(self, name: str) -> None:
        """End the switch before each step of one run; then finish it, and from the same state undo
        it. On both sides of the commit, a real SIGKILL has to leave the files of that state, and a
        real command has to complete them; the dates are fixed so that the commits are the same. The
        repositories are packed first: one is copied for each state, the other fetched from."""
        self.env.update(FIXED_DATES)
        for repository in (self.code, self.source):
            self.git(repository, "repack", "-adq")
        self.old_head, self.old_tree = self.head(), self.head("HEAD^{tree}")
        start = self.home.parent / "start"
        shutil.copytree(self.home, start, symlinks=True)
        committed: list[bool] = []
        snapshots: dict[int, tuple] = {}
        finish = support.Stops(self, self.home, lambda: self.finish(name, self.ravdo_in_fork))
        undo = support.Stops(self, self.home, lambda: self.undo(name, self.ravdo_in_fork))

        def before_step(step: str) -> None:
            if finish.in_second_run or undo.in_second_run:
                return
            committed.append(self.committed())
            if step in (LAST_BEFORE_THE_COMMIT, FIRST_AFTER_IT):
                snapshots[len(committed)] = self.files()
            for then, stops in (("finish", finish), ("undo", undo)):
                with self.subTest(then=then, committed=committed[-1]):
                    stops(step)

        with steps_seen(before_step):
            done = in_this_process(
                lambda: framework.main(config.load(self.code), [name]),
                self.env,
                self.code / ".ravdo",
            )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.settled()
        self.assertGreaterEqual(len(committed), 6, finish.seen)
        self.assertEqual(finish.stopped, undo.stopped)
        self.assertEqual([committed[at - 1] for at in snapshots], [False, True], finish.seen)
        for (at, files), then in zip(snapshots.items(), (self.finish, self.undo), strict=True):
            with self.subTest(killed=at):
                self.back_to(start)
                self.assertTrue(here.kill(self, name, at))
                self.assertEqual(self.files(), files)
                then(name, self.ravdo)

    def committed(self) -> bool:
        return self.head() != self.old_head

    def finish(self, name: str, ravdo: Ravdo) -> None:
        """It may refuse only after the commit, when nothing was left to finish."""
        made = self.committed()
        done = ravdo("framework", name)
        if done.returncode:
            self.assertIn("already", done.stderr)
            self.assertTrue(made)
        self.settled()
        self.assertNotEqual(self.head("HEAD^{tree}"), self.old_tree)

    def undo(self, name: str, ravdo: Ravdo) -> None:
        """It may refuse only when the switch was stopped before it changed anything."""
        made = self.committed()
        done = ravdo("framework", "commit" if name == "pin" else "pin")
        if done.returncode:
            self.assertIn("already", done.stderr)
        self.settled()
        self.assertEqual(self.head("HEAD^{tree}"), self.old_tree)
        self.assertEqual(self.committed(), made)

    def ravdo_in_fork(self, *args: str) -> subprocess.CompletedProcess:
        """`self.ravdo` for a fork that ends after it: the project's own entry file, without a
        Python start. The environment, folder and signal handlers are those of a new process."""
        for signum in (signal.SIGTERM, signal.SIGHUP):
            signal.signal(signum, signal.SIG_DFL)
        os.chdir(self.code)
        sys.argv = [".ravdo/ravdo", *args]
        return in_this_process(run_entry, self.env, self.code / ".ravdo")

    def files(self) -> tuple[dict[str, str], str]:
        """Every file of the project, its repository and the cache; of git's index only what it
        lists, since the rest of it is the times of the files."""
        found = pinned.entry.entries(self.home)
        del found["code/.git/index"]
        return found, self.git(self.code, "ls-files", "--stage")

    def back_to(self, saved: Path) -> None:
        shutil.rmtree(self.home)
        shutil.copytree(saved, self.home, symlinks=True)


class InterruptedTest(EveryStepBase):
    @slow
    def test_check_doctor_and_the_other_switches_name_it(self):
        head = self.head()
        self.assertTrue(here.kill(self, "pin", 5))
        self.assertEqual(self.head(), head)
        for args in (["check"], ["doctor", "--offline"], here.newest(self.source),
                     ["workflow", "external", str(self.workflow)]):  # fmt: skip
            done = self.ravdo(*args)
            self.assertEqual(done.returncode, 1, args)
            for name in ("pin", "commit"):
                self.assertIn(f"`.ravdo/ravdo framework {name}`", done.stdout + done.stderr, args)
        self.assertIn("nothing was committed", self.ok("framework", "commit", **here.OFFLINE))
        self.assertEqual(self.head(), head)
        self.clean(self.code)
        self.assertFalse((self.code / here.OTHER).exists())
        self.assertNotIn("framework:", self.ok("check"))

    @slow
    def test_every_step_of_pin_can_be_finished_and_undone(self):
        self.every_step("pin")

    @slow
    def test_an_edit_made_after_the_stop_is_not_lost(self):
        self.assertTrue(here.kill(self, "pin", 5))
        path = self.code / ".ravdo/lib/ravdo/versions.py"
        path.write_text(path.read_text() + "# mine\n")
        done = self.ravdo("framework", "commit")
        self.assertIn("# mine", path.read_text(), done.stderr)
        self.start(here.build_in_place, "pinned in place")
        self.assertTrue(here.kill(self, "commit", 3))
        path.write_text(path.read_text() + "# mine\n")
        for name in ("commit", "pin"):
            done = self.ravdo("framework", name)
            self.assertEqual(done.returncode, 1, done.stdout)
            self.assertIn("versions.py", done.stderr)
            self.assertIn("# mine", path.read_text())


if __name__ == "__main__":
    unittest.main()
