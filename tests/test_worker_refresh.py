"""`ravdo worker refresh`: rebase an idle worker's worktree on the base branch.

A real temp repository with a real linked worktree; the monitor status is stubbed.
"""

import contextlib
import io
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import config, worker, worker_refresh

TOML = '[project]\nname = "demo"\nprefix = "rv"\n'


def git(cwd, *args):
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True
    ).stdout


def build(at: Path) -> None:
    """`repo` with one commit, and `wt`, the worktree of a worker with another."""
    root, wt = at / "repo", at / "wt"
    root.mkdir(parents=True)
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "t")
    git(root, "config", "user.email", "t@example.invalid")  # privacy-ok
    (root / "ravdo.toml").write_text(TOML)
    (root / "a.txt").write_text("base\n")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "base")
    git(root, "worktree", "add", "-qb", "feat/rv-33-slug", str(wt))
    (wt / "b.txt").write_text("work\n")
    git(wt, "add", "-A")
    git(wt, "commit", "-qm", "worker change")


class RefreshBase(unittest.TestCase):
    def setUp(self):
        tmp = support.mkdtemp()
        self.root, self.wt = tmp / "repo", tmp / "wt"
        support.copy_repositories(tmp, build)
        self.cfg = config.load(self.root)
        self.status = "idle"

    def advance_main(self, name="c.txt", text="new\n"):
        (self.root / name).write_text(text)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", f"main {name}")

    def refresh(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with (
            patch.object(worker_refresh, "agent_status", lambda cfg, name, wt: self.status),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            rc = worker.main(self.cfg, ["refresh", *args])
        return rc, out.getvalue(), err.getvalue()


class RefreshTest(RefreshBase):
    def test_rebases_an_idle_worker_on_the_base(self):
        self.advance_main()
        rc, out, err = self.refresh("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertTrue((self.wt / "c.txt").is_file())
        self.assertTrue((self.wt / "b.txt").is_file())
        self.assertEqual(git(self.wt, "rev-list", "--count", "main..HEAD").strip(), "1")
        self.assertIn("rebased", out)

    def test_already_current_changes_nothing(self):
        head = git(self.wt, "rev-parse", "HEAD")
        rc, out, err = self.refresh("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertEqual(git(self.wt, "rev-parse", "HEAD"), head)
        self.assertIn("up to date", out)

    def test_refuses_a_busy_worker(self):
        self.advance_main()
        for status in ("working", "blocked"):
            self.status = status
            head = git(self.wt, "rev-parse", "HEAD")
            rc, out, err = self.refresh("RV-33")
            self.assertEqual(rc, 1)
            self.assertIn(status, err)
            self.assertEqual(git(self.wt, "rev-parse", "HEAD"), head)

    def test_a_gone_or_done_agent_may_be_refreshed(self):
        self.advance_main()
        self.status = "gone"
        self.assertEqual(self.refresh("RV-33")[0], 0)

    def test_refuses_a_dirty_worktree(self):
        self.advance_main()
        (self.wt / "b.txt").write_text("edited\n")
        head = git(self.wt, "rev-parse", "HEAD")
        rc, out, err = self.refresh("RV-33")
        self.assertEqual(rc, 1)
        self.assertIn("uncommitted", err)
        self.assertIn("b.txt", err)
        self.assertEqual(git(self.wt, "rev-parse", "HEAD"), head)

    def test_conflict_aborts_the_rebase_and_lists_the_files(self):
        (self.wt / "a.txt").write_text("worker side\n")
        git(self.wt, "commit", "-qam", "worker edits a")
        self.advance_main("a.txt", "main side\n")
        head = git(self.wt, "rev-parse", "HEAD")
        rc, out, err = self.refresh("RV-33")
        self.assertEqual(rc, 1)
        self.assertIn("conflict", err)
        self.assertIn("a.txt", err)
        self.assertIn("aborted", err)
        self.assertEqual(git(self.wt, "rev-parse", "HEAD"), head)
        self.assertEqual(git(self.wt, "status", "--porcelain").strip(), "")
        gitdir = git(self.wt, "rev-parse", "--git-path", "rebase-merge").strip()
        self.assertFalse((self.wt / gitdir).exists())

    def test_unknown_task_and_bad_usage(self):
        self.assertEqual(self.refresh("RV-99")[0], 1)
        self.assertEqual(self.refresh()[0], 2)
        self.assertEqual(self.refresh("nope")[0], 1)


if __name__ == "__main__":
    unittest.main()
