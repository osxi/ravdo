"""A `framework pin|commit` that is killed is finished or undone by the two commands (CDR-0055).

The projects, and what kills a switch at a step, are in test_framework_switch.py. The steps of
`commit` are in test_framework_interrupted_commit.py, so that the runner does both at once.
"""

import os
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

import test_framework_switch as here
from ravdo import pinned
from support import slow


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
        """Kill the switch at each step in turn; then finish it, and from the same state undo it."""
        head, tree = self.head(), self.head("HEAD^{tree}")
        start, killed = self.home.parent / "start", self.home.parent / "killed"
        shutil.copytree(self.home, start, symlinks=True)
        step, seen = 1, set()
        while here.kill(self, name, step):
            made = self.head() != head
            seen.add("after" if made else "before")
            shutil.rmtree(killed, ignore_errors=True)
            shutil.copytree(self.home, killed, symlinks=True)
            with self.subTest(step=step, committed=made):
                done = self.ravdo("framework", name)
                if done.returncode:  # nothing was left to finish
                    self.assertIn("already", done.stderr)
                    self.assertTrue(made)
                self.settled()
                self.assertNotEqual(self.head("HEAD^{tree}"), tree)
                self.back_to(killed)
                done = self.ravdo("framework", "commit" if name == "pin" else "pin")
                if done.returncode:  # stopped before it changed anything
                    self.assertIn("already", done.stderr)
                self.settled()
                self.assertEqual(self.head("HEAD^{tree}"), tree)
                self.assertEqual(self.head() == head, not made)
            self.back_to(start)
            step += 1
        self.assertGreater(step, 6)
        self.assertEqual(seen, {"before", "after"})
        self.settled()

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
