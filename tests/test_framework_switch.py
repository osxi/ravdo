"""`ravdo framework pin|commit` in a project that keeps its workflow in place (ADR-0011, RV-399).

The projects and the source are those of test_pinned_project.py: scratch repositories, no network,
no user cache. What a pin means for upgrades and older commits is in test_framework_versions.py.
"""

import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import support
import test_pinned_project as base
import test_workflow_switch as switch
from ravdo import lock, pinned
from support import slow

TRACKED, VERSION, NEXT = base.TRACKED, base.VERSION, base.NEXT
OTHER = ".ravdo/worker/codex-worker.rules"  # what the install of one agent lacks
OFFLINE = {"RAVDO_SOURCE": "/nonexistent", "RAVDO_CACHE": "/nonexistent"}
# Runs a command of the project and kills it, as the power button would, at one call of a step.
KILLED = """import os, signal, sys
sys.path.insert(0, ".ravdo/lib")
at, count = int(sys.argv[1]), 0
from ravdo import cli, install, modules, pinned, workflow
modules.load_all()

def step(real, after=False):
    def run(*args, **kw):
        global count
        count += 1
        if count == at and not after:
            os.kill(os.getpid(), signal.SIGKILL)
        out = real(*args, **kw)
        if count == at:
            os.kill(os.getpid(), signal.SIGKILL)
        return out
    return run

real = install.git
def git(root, *args, **kw):
    global count
    if "reset" in args:  # the commit is made, the index is old
        count += 1
        if count == at:
            os.kill(os.getpid(), signal.SIGKILL)
    return real(root, *args, **kw)
install.git = git
workflow.put = step(workflow.put)
install.commit = step(install.commit)
code = cli.main(["framework", sys.argv[2]])
print("steps", count)
sys.exit(code)
"""


def build_in_place(at: Path) -> None:
    """test_pinned_project's committed project after `framework pin`."""
    shutil.copytree(support.template(("pinned",), base.build), at, symlinks=True)
    done = subprocess.run(
        [sys.executable, ".ravdo/ravdo", "framework", "pin"],
        cwd=at / "code",
        env=base.environment(at),
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stdout + done.stderr


def newest(source: Path) -> list[str]:
    """The upgrade of a committed project, whose lock names an address that does not exist."""
    return ["upgrade", "--from", str(source), "--to", NEXT]


def kill(case: "Base", name: str, at: int) -> bool:
    """Whether the switch was killed at step `at`, not done before it."""
    done = subprocess.run(
        [sys.executable, "-c", KILLED, str(at), name],
        cwd=case.code, env=case.env, capture_output=True, text=True,
    )  # fmt: skip
    case.assertIn(done.returncode, (0, -9), done.stdout + done.stderr)
    return done.returncode != 0


class Base(base.Base):
    def in_place(self) -> None:
        self.start(build_in_place, "pinned in place")

    def head(self, what: str = "HEAD") -> str:
        return self.git(self.code, "rev-parse", what).strip()

    def refuses(self, *args: str, says: str, **env) -> str:
        before = self.state()
        done = self.ravdo(*args, **env)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(says, done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(self.state(), before)
        return done.stderr

    def clone(self, name: str = "clone") -> Path:
        self.git(self.home, "clone", "-q", str(self.code), str(self.home / name))
        return self.home / name


class RoundTripTest(Base):
    def test_pin_then_commit_gives_back_the_same_tree_offline(self):
        before, tree = self.head(), self.head("HEAD^{tree}")
        out = self.ok("framework", "pin")
        self.assertIn(f"v{VERSION}", out)
        self.assertEqual(self.tracked(), TRACKED)
        self.assertEqual(self.head("HEAD~1"), before)
        self.clean(self.code)
        for path in ("ravdo.toml", "backlog", "docs/records", "AGENTS.md"):
            self.assertTrue(self.git(self.code, "ls-files", path), path)
        self.assertTrue((self.code / OTHER).is_file())
        self.ok("framework", "commit", **OFFLINE)
        self.assertEqual(self.head("HEAD~2"), before)
        self.assertEqual(self.head("HEAD^{tree}"), tree)
        self.clean(self.code)
        self.assertFalse((self.code / OTHER).exists())
        self.assertEqual(list((self.code / ".ravdo").glob("*.local.*")), [])

    @slow
    def test_another_clone_finds_the_lock_in_the_history(self):
        tree = self.head("HEAD^{tree}")
        self.ok("framework", "pin")
        clone = self.clone()
        self.ok("version", cwd=clone)
        self.ok("framework", "commit", cwd=clone, **OFFLINE)
        self.assertEqual(self.git(clone, "rev-parse", "HEAD^{tree}").strip(), tree)

    @slow
    def test_after_an_upgrade_the_old_source_commit_is_not_kept(self):
        self.in_place()
        self.ok("upgrade")
        self.assertEqual(self.tracked(), TRACKED)
        self.clean(self.code)
        clone = self.clone()
        self.ok("version", cwd=clone)
        self.ok("framework", "commit", cwd=clone)
        there = json.loads((clone / lock.PATH).read_text())
        self.assertEqual((there["version"], there["source_commit"]), (NEXT, ""))
        self.assertEqual(there["source"], base.LOCK_SOURCE)
        self.ok("framework", "commit")  # the clone that upgraded knows the commit
        here = json.loads((self.code / lock.PATH).read_text())
        commit = self.git(self.source, "rev-parse", f"v{NEXT}^{{commit}}").strip()
        self.assertEqual((here["version"], here["source_commit"]), (NEXT, commit))
        self.assertEqual(here["files"], there["files"])


class RefusalTest(Base):
    def test_an_edited_framework_file(self):
        path = self.code / ".ravdo/lib/ravdo/versions.py"
        path.write_text(path.read_text() + "# mine\n")
        self.refuses("framework", "pin", says="uncommitted")
        self.git(self.code, "commit", "-qam", "edit")
        self.refuses("framework", "pin", says="lib/ravdo/versions.py")

    def test_usage_and_a_switch_to_what_is_there(self):
        done = self.ravdo("framework")
        self.assertEqual(done.returncode, 2)
        self.assertIn("usage: ravdo framework pin | commit", done.stderr)
        self.refuses("framework", "commit", says="already")
        self.in_place()
        self.refuses("framework", "pin", says="already")

    @slow
    def test_what_workflow_external_refuses(self):
        self.in_place()
        path = self.code / ".ravdo/lib/ravdo/versions.py"
        text = path.read_text()
        path.write_text(text + "# mine\n")
        self.ravdo("version")  # refused too, and makes the lock file
        self.refuses("framework", "commit", says="lib/ravdo/versions.py")
        path.write_text(text)
        for name in ("commit", "pin"):
            with self.subTest(name):
                if name == "pin":
                    self.start(base.build, "pinned")
                switch.write(self.code, "new.txt", "x\n")
                self.refuses("framework", name, says="uncommitted")
                (self.code / "new.txt").unlink()
                tree = self.home / "tree"
                self.git(self.code, "worktree", "add", "-q", "-b", "side", str(tree))
                self.refuses("framework", name, says=str(tree))
                self.git(self.code, "worktree", "remove", "--force", str(tree))
                self.git(self.code, "checkout", "-q", "side")
                self.refuses("framework", name, says="main")
        self.pinned()
        for name in ("commit", "pin"):
            self.refuses("framework", name, says="separate workflow repository")

    @slow
    def test_a_failed_switch_is_undone(self):
        hook = "#!/bin/sh\necho no >&2\nexit 1\n"
        switch.write(self.code, ".git/hooks/pre-commit", hook, 0o755)
        self.refuses("framework", "pin", says="commit")
        self.assertFalse((self.code / OTHER).exists())
        self.in_place()
        switch.write(self.code, ".git/hooks/pre-commit", hook, 0o755)
        self.refuses("framework", "commit", says="commit")
        self.ok("version", **OFFLINE)

    @slow
    def test_a_commit_hook_that_runs_check_does_not_stop_it(self):
        hook = f"#!/bin/sh\nexec {sys.executable} .ravdo/ravdo check\n"
        switch.write(self.code, ".git/hooks/pre-commit", hook, 0o755)
        self.ok("framework", "pin")
        self.ok("framework", "commit")


class InterruptedTest(Base):
    def kill(self, name: str, at: int) -> bool:
        return kill(self, name, at)

    @support.slow
    def test_check_doctor_and_the_other_switches_name_it(self):
        head = self.head()
        self.assertTrue(self.kill("pin", 5))
        self.assertEqual(self.head(), head)
        for args in (["check"], ["doctor", "--offline"], newest(self.source),
                     ["workflow", "external", str(self.workflow)]):  # fmt: skip
            done = self.ravdo(*args)
            self.assertEqual(done.returncode, 1, args)
            for name in ("pin", "commit"):
                self.assertIn(f"`.ravdo/ravdo framework {name}`", done.stdout + done.stderr, args)
        self.assertIn("nothing was committed", self.ok("framework", "commit", **OFFLINE))
        self.assertEqual(self.head(), head)
        self.clean(self.code)
        self.assertFalse((self.code / OTHER).exists())
        self.assertNotIn("framework:", self.ok("check"))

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
        while self.kill(name, step):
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

    @slow
    def test_every_step_of_pin_can_be_finished_and_undone(self):
        self.every_step("pin")

    @slow
    def test_every_step_of_commit_can_be_finished_and_undone(self):
        self.in_place()
        self.every_step("commit")

    def back_to(self, saved: Path) -> None:
        shutil.rmtree(self.home)
        shutil.copytree(saved, self.home, symlinks=True)

    @slow
    def test_an_edit_made_after_the_stop_is_not_lost(self):
        self.assertTrue(self.kill("pin", 5))
        path = self.code / ".ravdo/lib/ravdo/versions.py"
        path.write_text(path.read_text() + "# mine\n")
        done = self.ravdo("framework", "commit")
        self.assertIn("# mine", path.read_text(), done.stderr)
        self.start(build_in_place, "pinned in place")
        self.assertTrue(self.kill("commit", 3))
        path.write_text(path.read_text() + "# mine\n")
        for name in ("commit", "pin"):
            done = self.ravdo("framework", name)
            self.assertEqual(done.returncode, 1, done.stdout)
            self.assertIn("versions.py", done.stderr)
            self.assertIn("# mine", path.read_text())


class GuardTest(Base):
    def test_check_names_what_git_should_not_track_or_no_longer_does(self):
        self.in_place()
        self.assertIn("framework: clean", self.ok("check"))
        self.git(self.code, "add", "-f", ".ravdo/VERSION", ".ravdo/lock.json")
        self.git(self.code, "rm", "-q", "--cached", ".ravdo/pin.json")
        (self.code / ".ravdo/.gitignore").unlink()
        done = self.ravdo("check")
        self.assertEqual(done.returncode, 1)
        for rel in (
            ".ravdo/VERSION: tracked",
            ".ravdo/lock.json: tracked",
            ".ravdo/pin.json: not tracked",
            ".ravdo/.gitignore: missing or changed",
        ):
            self.assertIn(f"framework: {rel}", done.stdout)


class DocsTest(unittest.TestCase):
    def test_usage_lists_the_command(self):
        from ravdo import cli, dispatch

        self.assertIn("  framework pin | commit", cli.USAGE)
        self.assertIn("framework", dispatch.BUILTINS)


if __name__ == "__main__":
    unittest.main()
