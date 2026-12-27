"""`worker finish` with `[policy] shared_main`: two clones land on one remote main (RV-410).

Real clones, worktrees and pushes to a bare remote. The project's own commands and the full check
are a stub that records its calls; the quick steps run for real. The conflicts, and the stops and
refused pushes, are in two modules beside this one, so that the runner does all three at once.
"""

import contextlib
import io
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import support
import test_worker_land as land
from ravdo import config, records, shared_main, worker_common, worker_finish

git = support.git
POLICY = "[policy]\nshared_main = true\npush_after_integrate = true\n"
TASK_FILE = "backlog/tasks/rv-8 - Synthetic-slice.md"
FULL = "check --full"
FILES = {
    "ravdo.toml": land.TOML + land.GOOD + POLICY,
    "state.txt": "GOOD\n",
    ".gitignore": "reports/\ntelemetry/\n*.local.*\n" + land.LINKS,
    "backlog/config.yml": 'task_prefix: "rv"\n',
    "backlog/milestones/m-1 - one.md": "---\nid: m-1\ntitle: One\n---\n",
    TASK_FILE: land.TASK,
}


def build(at: Path, files: dict[str, str]) -> None:
    _remote, a, b = support.two_clones(at, files)
    (a / ".ravdo").symlink_to(support.REPO / "framework")
    with contextlib.redirect_stdout(io.StringIO()):
        records.main(["sync"], config.load(a), "RV")
    git(a, "add", "-A")
    git(a, "commit", "-qm", "framework")
    git(a, "push", "-q")
    git(b, "pull", "-q")


class SharedBase(land.LandBase):
    """Coordinator a has a finished worker on RV-8; coordinator b shares the remote main."""

    real = False
    board, files = "backlog-md", FILES

    def setUp(self):
        self.tmp = support.mkdtemp()
        env = {"RAVDO_BACKLOG_CLI": f"{sys.executable} {land.FAKE_BACKLOG}"}
        patcher = patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        for name in ("AGENT_NAME", "RAVDO_ROOT"):
            os.environ.pop(name, None)
        self.ci, self.ran = [], []
        read_ci = patch.object(worker_finish, "read_ci", self.fake_ci)
        read_ci.start()
        self.addCleanup(read_ci.stop)
        self.project("p")

    def fake_ci(self, _cfg, sha):
        self.ci.append(sha)
        return "passed", ""

    def project(self, name: str) -> None:
        at = self.tmp / name
        made = support.template(("two clones", self.board), lambda to: build(to, self.files))
        shutil.copytree(made, at, symlinks=True)
        self.remote, self.root, self.other = at / "remote.git", at / "a", at / "b"
        for clone in (self.root, self.other):
            git(clone, "remote", "set-url", "origin", str(self.remote))
        self.start = self.head(self.root)
        self.wt = at / "wt"
        git(self.root, "worktree", "add", "-qb", land.BRANCH, str(self.wt), "main")
        self.commit(self.wt, "work", more="x\n")
        self.bench = at / ".ravdo-worktrees/a/finish-rv-8"
        self.board_bench = at / ".ravdo-worktrees/a/board-rv-8"

    def other_pushes(self, message: str, **files: str) -> str:
        """Coordinator b lands a commit."""
        git(self.other, "pull", "-q", "--no-rebase", "--no-edit")
        made = self.commit(self.other, message, **files)
        git(self.other, "push", "-q")
        return made

    def other_lands_code(self, n: int = 1):
        return lambda: self.other_pushes(f"code {n}", **{f"other{n}": "x\n"})

    def other_claims(self) -> None:
        self.other_pushes("Claim RV-9", backlog__other="claimed\n")

    def claims_here(self) -> str:
        return self.commit(self.root, "Claim RV-7", backlog__mine="claimed\n")

    def on_remote(self) -> set[str]:
        return set(git(self.remote, "ls-tree", "-r", "--name-only", "main").splitlines())

    def tips(self) -> tuple[str, str]:
        return git(self.remote, "rev-parse", "main"), git(self.root, "rev-parse", "main")

    def full_checks(self) -> int:
        return self.ran.count(FULL)

    def stubbed(self, *during_check):
        return self.during("check", *during_check)

    def assert_landed(self, *files: str) -> None:
        """Both branches are on one commit that has the slice, and nothing is left behind."""
        remote, local = self.tips()
        self.assertEqual(remote, local)
        self.assertLessEqual({"more.txt", *files}, self.on_remote())
        self.assertFalse(self.wt.exists())
        for left in (self.bench, self.board_bench):
            self.assertFalse(left.exists())
        self.assertEqual(list((self.root / "reports").rglob("*.json")), [])
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def assert_untouched(self, remote: str = "") -> None:
        self.assertEqual(self.tips(), (remote or self.start, self.start))
        self.assertTrue(self.wt.exists())
        self.assertFalse(self.bench.exists())


class LandTest(SharedBase):
    def test_a_slice_and_its_board_land_when_nothing_else_moves(self):
        self.write(self.root, "backlog/new.md", "n\n")
        with self.stubbed():
            self.ok()
        self.assert_landed("backlog/new.md")
        self.assertEqual(self.full_checks(), 1)
        self.assertEqual(
            git(self.remote, "log", "--first-parent", "--format=%s", "main").splitlines(),
            [
                "Close out RV-8: board and records",
                f"Merge branch '{land.BRANCH}'",
                "framework",
                "base",
            ],
        )
        code = git(self.root, "rev-parse", "main^1")
        self.assertEqual(self.ci, [code], "CI is read for the code, not for the board after it")

    def test_the_slice_lands_on_what_another_clone_pushed_before(self):
        theirs = self.other_lands_code()()
        with self.stubbed():
            self.ok()
        self.assert_landed("other1.txt")
        self.assertEqual(self.full_checks(), 1)
        self.assertEqual(git(self.root, "rev-parse", "main^1"), theirs)

    def test_a_claim_pushed_during_the_check_gets_the_quick_steps(self):
        with self.stubbed(self.other_claims):
            out = self.ok()
        self.assert_landed("backlog/other.txt")
        self.assertEqual(self.full_checks(), 1)
        self.assertIn("== privacy scan", out)

    def test_what_landed_differs_from_what_was_checked_only_on_the_board(self):
        checked = []

        def cli(cfg, *args):
            if args == ("check", "--full"):
                checked.append(git(cfg.root, "rev-parse", "HEAD"))
                n = len(checked)
                if n < 3:
                    self.other_lands_code(n)()
                self.commit(self.root, "claim", **{f"backlog__c{n}": "c\n"})
            return 0

        with patch.object(worker_common, "run_cli", cli):
            self.ok()
        self.assert_landed("other1.txt", "other2.txt", *(f"backlog/c{n}.txt" for n in (1, 2, 3)))
        self.assertEqual(len(checked), 3)
        changed = git(self.root, "diff", "--name-only", checked[-1], "main").splitlines()
        self.assertEqual(changed, ["backlog/c3.txt"])

    @support.slow
    def test_after_three_full_checks_nothing_has_landed(self):
        with self.stubbed(*(self.other_lands_code(n) for n in (1, 2, 3))):
            self.assertIn("nothing landed", self.refused())
        self.assertEqual(self.full_checks(), 3)
        self.assert_untouched(self.head(self.other))
        with self.stubbed():
            self.ok()
        self.assert_landed("other3.txt")

    def test_unpushed_board_commits_are_kept_and_reach_the_remote(self):
        mine = self.claims_here()
        self.other_claims()
        with self.stubbed():
            self.ok()
        self.assert_landed("backlog/mine.txt", "backlog/other.txt")
        git(self.remote, "merge-base", "--is-ancestor", mine, "main")

    def test_a_board_commit_made_between_the_push_and_the_local_move_lands_too(self):
        real, left = shared_main.push, [self.claims_here]

        def push(*args):
            done = real(*args)
            if left:
                left.pop()()
            return done

        with self.stubbed(), patch.object(shared_main, "push", push):
            self.ok()
        self.assert_landed("backlog/mine.txt")
        self.assertEqual(self.full_checks(), 1)

    def test_a_failed_check_changes_neither_branch(self):
        theirs = self.other_lands_code()()
        with patch.object(worker_common, "run_cli", lambda _cfg, *args: int(args[0] == "check")):
            self.assertIn("check --full failed", self.refused())
        self.assert_untouched(theirs)

    def test_a_slice_of_docs_only_skips_the_ci_wait(self):
        git(self.wt, "reset", "-q", "--hard", "HEAD^")
        self.commit(self.wt, "docs", docs__page="x\n")
        with self.stubbed():
            self.assertIn("skipped the CI wait", self.ok())
        self.assertEqual(self.ci, [])

    def test_no_push_is_ever_forced(self):
        calls, real = [], subprocess.run

        def spy(argv, *args, **options):
            calls.append([str(a) for a in argv])
            return real(argv, *args, **options)

        self.write(self.root, "backlog/new.md", "n\n")
        moves = self.other_lands_code(), self.other_claims
        with self.stubbed(*moves), patch.object(subprocess, "run", spy):
            self.ok()
        pushes = [c for c in calls if c[0] == "git" and "push" in c and str(self.other) not in c]
        self.assertGreaterEqual(len(pushes), 2)
        for argv in pushes:
            self.assertFalse(any(a.startswith(("-f", "--force", "+")) for a in argv), argv)
            self.assertRegex(argv[-1], r"^[0-9a-f]{40}:refs/heads/main$")

    def test_another_branch_in_the_main_checkout_is_refused(self):
        git(self.root, "checkout", "-qb", "side")
        with self.stubbed():
            self.assertIn("main", self.refused())
        self.assertEqual(self.full_checks(), 0)
        self.assertTrue(self.wt.exists())


class UnreachableTest(SharedBase):
    def setUp(self):
        super().setUp()
        self.write(self.root, "backlog/new.md", "n\n")
        self.away = self.remote.with_name("gone.git")

    def assert_the_board_edit_is_not_committed(self) -> None:
        self.assertIn("backlog/new.md", git(self.root, "status", "--porcelain", "-uall"))

    def test_finish_stops_before_it_changes_anything(self):
        refs = git(self.root, "for-each-ref")
        self.remote.rename(self.away)
        with self.stubbed():
            self.assertIn("cannot fetch main from origin", self.refused())
        self.assertEqual(self.ran, [])
        self.assertEqual(git(self.root, "for-each-ref"), refs)
        self.assertFalse((self.root / "reports").exists())
        self.assertTrue(self.wt.exists())
        self.assert_the_board_edit_is_not_committed()

    @support.slow
    def test_so_does_a_second_run_whose_worktree_is_gone(self):
        with self.stubbed(), patch.object(worker_finish, "commit_board", side_effect=OSError("x")):
            self.refused()
        self.assertFalse(self.wt.exists())
        self.remote.rename(self.away)
        with self.stubbed():
            self.assertIn("cannot fetch", self.refused())
        self.assert_the_board_edit_is_not_committed()
        self.away.rename(self.remote)
        with self.stubbed():
            self.ok()
        self.assert_landed("backlog/new.md")


if __name__ == "__main__":
    unittest.main()
