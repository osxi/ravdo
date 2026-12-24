"""What a pin means for the other switch, upgrades and older commits (ADR-0011, RV-399).

The tests of real old releases read this repository's own tags; a clone without them skips those.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

import support
import test_framework_switch as here
import test_pinned_project as base
import test_workflow_switch as switch
from ravdo import install, lock, pinned, upgrade, workflow
from support import slow
from test_framework_switch import OFFLINE, OTHER, TRACKED, VERSION


class Base(here.Base):
    """Named here, so that unittest does not collect the other module's tests."""


@slow
class WorkflowTest(Base):
    def test_external_in_a_fresh_clone_and_internal_keep_the_pin(self):
        self.in_place()
        clone = self.clone()
        pin = (self.code / ".ravdo/pin.json").read_bytes()
        self.ok("version", cwd=clone)
        self.ok("workflow", "external", str(self.workflow), cwd=clone, **OFFLINE)
        self.assertEqual(self.tracked(clone), TRACKED)
        self.assertNotIn("ravdo.toml", self.git(clone, "ls-files"))
        self.assertIn("All checks passed.", self.ok("check", cwd=clone))
        self.clean(clone, self.workflow)
        out = self.ok("workflow", "internal", cwd=clone, **OFFLINE)
        self.assertIn("framework commit", out)
        self.assertEqual(self.tracked(clone), TRACKED)
        self.assertEqual((clone / ".ravdo/pin.json").read_bytes(), pin)
        self.assertIn("ravdo.toml", self.git(clone, "ls-files"))
        self.clean(clone, self.workflow)
        self.assertEqual(self.git(clone, "diff", "--stat", self.head(), "HEAD"), "")

    def test_an_upgrade_between_the_two_is_known_when_the_framework_is_committed(self):
        self.in_place()
        self.ok("workflow", "external", str(self.workflow))
        self.assertTrue((self.workflow / lock.PATH).is_file())
        self.ok("upgrade")
        self.git(self.workflow, "add", "-A")
        self.git(self.workflow, "commit", "-qm", "upgrade")
        self.ok("workflow", "internal")
        self.assertEqual(self.tracked(), TRACKED)
        self.ok("framework", "commit")
        self.assertIn(f"managed files match {lock.PATH}", self.ravdo("doctor", "--offline").stdout)
        self.assertEqual(len(json.loads((self.code / lock.PATH).read_text())["source_commit"]), 40)


@slow
class UpgradeTest(Base):
    @property
    def newest(self) -> list[str]:
        return here.newest(self.source)

    def committed_branch(self) -> None:
        """A branch with the committed framework, in a clone that has unpacked a pin."""
        self.in_place()
        self.git(self.code, "checkout", "-q", "-B", "main", "HEAD~1")
        self.assertIn("/.ravdo/*\n", (self.code / ".git/info/exclude").read_text())

    def test_every_new_file_is_in_the_commit(self):
        self.committed_branch()
        out = self.ok(*self.newest)
        self.assertIn(".ravdo/ravdo framework pin", out)
        new = ".ravdo/docs/process/next.md"
        self.assertIn(new, self.tracked())
        self.clean(self.code)
        listed = json.loads((self.code / lock.PATH).read_text())["files"]
        self.assertEqual(sorted([*listed, lock.PATH]), sorted(self.tracked()))
        clone = self.clone()
        self.assertIn("doctor: clean", self.ravdo("doctor", "--offline", cwd=clone).stdout)

    def test_a_file_git_does_not_show_is_never_replaced(self):
        self.committed_branch()
        mine = self.code / ".ravdo/lib/ravdo/mine.py"
        mine.write_text("# mine\n")
        self.clean(self.code)  # the exclude line hides it
        self.refuses(*self.newest, says="lib/ravdo/mine.py")
        self.refuses(*self.newest, "--force", says="lib/ravdo/mine.py")
        self.assertIn("added: .ravdo/lib/ravdo/mine.py", self.ravdo("doctor", "--offline").stdout)
        self.refuses("framework", "pin", says="lib/ravdo/mine.py")

    def hidden(self) -> str:
        """A framework file that an ignore rule of the project kept out of an earlier commit."""
        rel = ".ravdo/lib/ravdo/versions.py"
        switch.write(self.code, ".gitignore", (self.code / ".gitignore").read_text() + "lib/\n")
        self.git(self.code, "rm", "-q", "--cached", rel)
        self.git(self.code, "commit", "-qam", "ignore lib/")
        self.clean(self.code)
        return rel

    def test_ravdos_own_file_that_git_never_got_is_committed(self):
        rel = self.hidden()
        self.ok(*self.newest)
        self.assertIn(rel, self.tracked())
        self.clean(self.code)

    def test_a_killed_pin_leaves_ravdos_own_file_that_git_never_got(self):
        rel = self.hidden()
        self.assertTrue(here.kill(self, "pin", 5))
        self.ok("framework", "commit", **OFFLINE)
        self.assertTrue((self.code / rel).is_file())
        self.assertIn(f"managed files match {lock.PATH}", self.ravdo("doctor", "--offline").stdout)

    def test_a_hidden_file_that_was_edited_is_still_refused(self):
        path = self.code / self.hidden()
        path.write_text(path.read_text() + "# mine\n")
        self.refuses(*self.newest, "--force", says="lib/ravdo/versions.py")

    def test_a_pinned_project_changes_the_pin_and_the_blocks(self):
        self.in_place()
        out = self.ok("upgrade")
        self.assertNotIn("framework pin", out)
        changed = self.git(self.code, "show", "--name-only", "--format=", "HEAD").split()
        self.assertLessEqual(set(changed), {*TRACKED, "AGENTS.md", "CLAUDE.md", "ravdo.toml"})
        self.assertIn(".ravdo/pin.json", changed)
        self.assertEqual(self.tracked(), TRACKED)
        self.assertIn("All checks passed.", self.ok("check"))


def tagged(tag: str) -> bool:
    done = subprocess.run(
        ["git", "-C", str(support.REPO), "rev-parse", "-q", "--verify", f"refs/tags/{tag}"],
        capture_output=True,
    )
    return done.returncode == 0


@slow
@unittest.skipUnless(tagged("v0.4.0") and tagged("v0.5.1"), "this clone has no release tags")
class OldReleasesTest(Base):
    """A project that had v0.4.0 and v0.5.1 committed before it was pinned to this version."""

    def setUp(self):
        super().setUp()
        self.marks = {}
        for tag in ("v0.4.0", "v0.5.1"):
            shutil.rmtree(self.code / ".ravdo")
            self.release(tag)
            lock.write(self.code, tag[1:], base.LOCK_SOURCE, "1" * 40)
            self.save(tag)
        shutil.rmtree(self.code / ".ravdo")
        install.copy_framework(self.code, ["claude"])
        lock.write(self.code, VERSION, base.LOCK_SOURCE, "1" * 40)
        support.precompile(self.code / ".ravdo")
        self.save("new")
        self.ok("framework", "pin")
        self.marks["pin"] = self.head()
        switch.write(self.code, "src/a.txt", "after\n")
        self.save("after")

    def release(self, tag: str) -> None:
        archive = subprocess.run(
            ["git", "-C", str(support.REPO), "archive", tag, "framework"],
            capture_output=True, check=True,
        ).stdout  # fmt: skip
        out = support.mkdtemp()
        subprocess.run(["tar", "-x", "-C", str(out)], input=archive, check=True)
        shutil.move(out / "framework", self.code / ".ravdo")
        (self.code / OTHER).unlink()

    def save(self, name: str) -> None:
        self.git(self.code, "add", "-A")
        self.git(self.code, "commit", "-qm", name)
        self.marks[name] = self.head()

    def test_every_move_works_and_add_all_finds_nothing(self):
        order = ["v0.4.0", "after", "v0.5.1", "v0.4.0", "new", "v0.4.0", "pin", "v0.5.1", "new",
                 "after"]  # fmt: skip
        for name in order:
            with self.subTest(name):
                self.git(self.code, "checkout", "-q", self.marks[name])
                self.git(self.code, "add", "-A")
                self.assertEqual(self.git(self.code, "status", "--porcelain"), "")
                self.ok("version")

    def test_bisect_across_the_pin(self):
        self.git(self.code, "bisect", "start", self.marks["after"], self.marks["v0.4.0"])
        self.ok("version")
        done = subprocess.run(
            ["git", "bisect", "run", sys.executable, "-c",
             "import subprocess, sys; from pathlib import Path\n"
             "assert not subprocess.call([sys.executable, '.ravdo/ravdo', 'version'])\n"
             "sys.exit(Path('src/a.txt').read_text() == 'after\\n')"],
            cwd=self.code, env=self.env, capture_output=True, text=True,
        )  # fmt: skip
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn(f"{self.marks['after']} is the first", done.stdout)
        self.git(self.code, "bisect", "reset")
        self.clean(self.code)

    def test_the_guides_command_clears_what_doctor_reports(self):
        text = (support.REPO / "docs/guide.md").read_text()
        command = re.search(r"^ *(git clean .* -- \.ravdo)$", text, re.M)[1]
        self.assertEqual(command, pinned.CLEAR)
        prices = self.code / lock.LOCAL_PRICES
        prices.write_text("{}\n")
        for name in ("v0.4.0", "v0.5.1"):
            with self.subTest(name):
                self.git(self.code, "checkout", "-q", self.marks[name])
                self.assertIn("managed file added", self.ravdo("doctor", "--offline").stdout)
                subprocess.run(command, shell=True, cwd=self.code, env=self.env, check=True)
                self.assertNotIn("managed file ", self.ravdo("doctor", "--offline").stdout)
                self.assertTrue(prices.is_file())
                self.git(self.code, "checkout", "-q", self.marks["after"])
                self.ok("version")

    def test_this_version_tells_leftovers_from_edits(self):
        """An unpacked newer release, then a commit that tracks this version."""
        self.ok("upgrade")
        self.git(self.code, "checkout", "-q", "-B", "main", self.marks["new"])
        out = self.ravdo("doctor", "--offline").stdout
        self.assertIn("left from another ravdo version", out)
        self.assertIn(pinned.CLEAR, out)
        self.assertNotIn("managed file added", out)
        differ = upgrade.drift(self.code, upgrade.read_lock(self.code)["files"])
        left = [".ravdo/docs/process/next.md", ".ravdo/migrations/0001_next.py", OTHER]
        self.assertEqual(differ, left)
        mine = self.code / ".ravdo/lib/ravdo/mine.py"
        mine.write_text("# mine\n")
        out = self.ravdo("doctor", "--offline").stdout
        self.assertIn("move .ravdo/lib/ravdo/mine.py out of .ravdo/ first", out)
        self.assertLess(out.index("move .ravdo/lib/ravdo/mine.py"), out.index(pinned.CLEAR))
        mine.unlink()
        self.ok("framework", "pin")
        self.assertEqual(self.tracked(), TRACKED)


class LeftoversTest(Base):
    def test_only_unchanged_files_of_the_stamp_are_leftovers(self):
        self.in_place()
        self.git(self.code, "checkout", "-q", "HEAD~1")
        with patch.dict(os.environ, self.env, clear=True):
            self.assertEqual(pinned.strays(self.code), ([OTHER], []))
            with (self.code / OTHER).open("a") as fh:
                fh.write("# mine\n")
            self.assertEqual(pinned.strays(self.code), ([], [OTHER]))
            self.assertEqual(workflow.pin_problems(self.code), [])


if __name__ == "__main__":
    unittest.main()
