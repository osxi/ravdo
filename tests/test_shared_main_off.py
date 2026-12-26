"""With `[policy] shared_main` off, `worker finish` makes the git calls it made before (RV-410), and
so do `launch`, `resume` and `commit` (RV-412).

`fixtures/finish-git-calls/` and `fixtures/claim-git-calls/` hold what git was asked, in order and
by every module, recorded on the code from before the setting did anything in those commands. A
change that is meant for all projects changes the files on purpose.
"""

import contextlib
import io
import re
import subprocess
import unittest
from unittest.mock import patch

import support
import test_worker_claim_boards as boards
import test_worker_land as land
import test_worker_two_repositories as two
from ravdo import config, worker, worker_finish

RECORDED = support.REPO / "tests" / "fixtures" / "finish-git-calls"
CLAIMS = RECORDED.with_name("claim-git-calls")


def git_calls(run, places: dict) -> str:
    """One line for each git call while `run` ran, without what differs between two runs."""
    calls, real = [], subprocess.run

    def spy(argv, *args, **options):
        if argv[0] == "git":
            calls.append(" ".join(argv[1:]))
        return real(argv, *args, **options)

    with patch.object(subprocess, "run", spy):
        run()
    text = re.sub(r"\b[0-9a-f]{40}\b", "<id>", "\n".join(calls))
    for place, name in places.items():
        text = text.replace(str(place), name)
    return text + "\n"


class OneRepositoryTest(land.LandBase):
    real = False
    maxDiff = None

    def calls(self) -> str:
        remote = self.tmp / "remote.git"
        support.git(self.tmp, "init", "-q", "--bare", "-b", "main", str(remote))
        policy = "[policy]\npush_after_integrate = true\n"
        self.write(self.root, "ravdo.toml", land.TOML + land.GOOD + policy)
        self.commit(self.root, "push")
        support.git(self.root, "remote", "add", "origin", str(remote))
        support.git(self.root, "push", "-q", "-u", "origin", "main")
        self.commit(self.wt, "work", more="x\n")
        self.write(self.root, "backlog/new.md", "n\n")
        passed = patch.object(worker_finish, "read_ci", lambda *_: ("passed", ""))
        places = {self.bench: "<bench>", self.wt: "<worker>", self.root: "<main>"}
        with self.during("check"), passed:
            return git_calls(self.ok, places)

    def test_the_git_calls_are_the_ones_from_before(self):
        self.assertEqual(self.calls(), (RECORDED / "one-repository.txt").read_text())


class TwoRepositoriesTest(two.Base):
    maxDiff = None

    def calls(self) -> str:
        bench = self.code.parent / ".ravdo-worktrees/code/finish-rv-8"
        places = {
            bench: "<bench>",
            self.wt: "<worker>",
            self.code: "<main>",
            self.workflow: "<workflow>",
        }
        return git_calls(lambda: self.ok("finish", "RV-8"), places)

    def test_the_git_calls_are_the_ones_from_before(self):
        self.assertEqual(self.calls(), (RECORDED / "two-repositories.txt").read_text())


class ClaimTest(boards.ClaimBase):
    maxDiff = None

    def assert_recorded(self, run, name: str) -> None:
        self.project("flat-files")
        calls = git_calls(run, {self.wt: "<worker>", self.root: "<main>"})
        self.assertEqual(self.subjects(), ["Claim RV-1 for rv1", "base"])
        self.assertEqual(calls, (CLAIMS / name).read_text())

    def test_launch_makes_the_git_calls_from_before(self):
        self.assert_recorded(self.launch, "launch.txt")

    def test_resume_makes_the_git_calls_from_before(self):
        self.assert_recorded(self.resume_waiting_codex, "resume.txt")


class CommitTest(land.LandBase):
    maxDiff = None

    def test_commit_makes_the_git_calls_from_before(self):
        self.write(self.root, "backlog/new.md", "n\n")

        def commit():
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(worker.main(config.load(self.root), ["commit", "RV-8"]), 0)

        calls = git_calls(commit, {self.wt: "<worker>", self.root: "<main>"})
        self.assertEqual(calls, (CLAIMS / "commit.txt").read_text())


if __name__ == "__main__":
    unittest.main()
