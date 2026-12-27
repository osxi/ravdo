"""The claim after launch and resume on the bundled flat-files and sqlite boards (RV-404).

The board is the real executable here; only Herdr is a fake. A line that launch prints for a claim
by hand is run as printed, in a shell.
"""

import json
import os
import shutil
import stat
import subprocess
import unittest
from pathlib import Path

import support
import test_worker as worker_tests
from ravdo import board_backend, config, worker_launch
from test_worker_finish import git

FILES = {"flat-files": "board/tasks/RV-1.json", "sqlite": "board/board.sqlite3"}
TITLE = "[CORE-001] Synthetic slice"
# A project's own board: the required verbs only, so no CLI, no `path`, no `paths`, no `claim`.
OWN_BOARD = """#!/usr/bin/env python3
import sys
sys.path.insert(0, "LIB")
from ravdo.board_sdk import Board, serve
from ravdo.flat_files import FlatFiles
class Own(FlatFiles):
    name = "own"
    paths = ()
    task_path = Board.task_path
    claim_task = Board.claim_task
serve(Own)
"""


def one_task(backend: str):
    def build(path: Path) -> None:
        path.mkdir()
        toml = worker_tests.TOML.replace("./ravdo-board-fake", backend)
        (path / "ravdo.toml").write_text(toml)
        board = board_backend.resolve(config.load(path))
        board.call("init", payload={"name": "demo", "prefix": "RV"})
        board.call("create", payload={"title": TITLE, "body": "Text.", "criteria": ["Works"]})

    return support.template(("one-task", backend), build)


class ClaimBase(worker_tests.WorkerTestBase):
    def project(self, backend: str) -> None:
        """A committed project whose board holds RV-1."""
        kind = backend if backend in FILES else "flat-files"
        shutil.copytree(one_task(kind) / "board", self.root / "board")
        toml = worker_tests.TOML.replace("./ravdo-board-fake", backend)
        (self.root / "ravdo.toml").write_text(toml)
        (self.root / ".gitignore").write_text("reports/\ntelemetry/\n")
        (self.root / "other.txt").write_text("a\n")
        (self.root / ".ravdo").symlink_to(support.REPO / "framework")
        self.cfg = config.load(self.root)
        self.board = board_backend.resolve(self.cfg)
        git(self.root, "config", "user.name", "t")
        git(self.root, "config", "user.email", "t@example.invalid")  # privacy-ok
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "base")

    def own_board(self) -> None:
        exe = self.root / "own-board"
        exe.write_text(OWN_BOARD.replace("LIB", str(support.REPO / "framework" / "lib")))
        exe.chmod(exe.stat().st_mode | stat.S_IXUSR)
        self.project("./own-board")

    def launch(self) -> tuple[str, str]:
        rc, out, err = self.run_worker(
            "launch", "1", "slice", "claude", "sonnet", "medium", "none", "n"
        )
        self.assertEqual(rc, 0, err)
        return out, err

    def resume_waiting_codex(self) -> tuple[str, str]:
        """`resume` for an agent that waits in the worktree a stopped launch left."""
        git(self.root, "worktree", "add", "-qb", "feat/rv-1-slice", str(self.wt))
        for item in worker_launch.permission_files("codex"):
            (self.wt / item["path"]).parent.mkdir(parents=True, exist_ok=True)
            (self.wt / item["path"]).write_text(item["content"])
        at = {"cwd": str(self.wt), "foreground_cwd": str(self.wt)}
        agent = {"agent": "codex", "agent_status": "idle", "pane_id": "p9", **at}
        os.environ["FAKE_AGENTS"] = json.dumps([agent])
        rc, out, err = self.run_worker("resume", "1", "codex", "gpt-x", "high", "none", "n")
        self.assertEqual(rc, 0, err)
        return out, err

    def task(self) -> dict:
        return self.board.call("get", "RV-1")["task"]

    def subjects(self) -> list[str]:
        return git(self.root, "log", "--format=%s").splitlines()

    def assert_claimed(self, backend: str, out: str, err: str) -> None:
        self.assertNotIn("could not claim", err)
        self.assertIn("claimed RV-1 on main for @rv1", out)
        self.assertEqual(self.subjects(), ["Claim RV-1 for rv1", "base"])
        changed = git(self.root, "show", "--name-only", "--format=", "HEAD").split()
        self.assertEqual(changed, [FILES[backend]])
        task = self.task()
        self.assertEqual((task["status"], task["title"]), ("In Progress", TITLE))
        self.assertIn("@rv1", task["body"])
        self.assertTrue(task["body"].startswith("Text."), task["body"])
        self.assertEqual(task["criteria"], [{"text": "Works", "done": False}])

    def run_printed(self, out: str) -> subprocess.CompletedProcess:
        """Run the command after `claim on main: ` as a person would paste it."""
        line = next(x for x in out.splitlines() if x.startswith("claim on main: "))
        env = {k: v for k, v in os.environ.items() if not k.startswith("RAVDO_")}
        return subprocess.run(
            line.removeprefix("claim on main: "),
            shell=True,
            cwd=self.root,
            env=env | support.SHARE_OFF,
            capture_output=True,
            text=True,
            timeout=60,
        )


class LaunchClaimTest(ClaimBase):
    def claims(self, backend: str) -> None:
        self.project(backend)
        (self.root / "other.txt").write_text("b\n")
        git(self.root, "add", "other.txt")  # staged and unrelated: stays out of the claim
        out, err = self.launch()
        self.assert_claimed(backend, out, err)
        self.assertIn("provider claude, model sonnet, effort medium", self.task()["body"])
        self.assertEqual(git(self.root, "status", "--porcelain").split(), ["M", "other.txt"])

    def test_launch_claims_on_flat_files(self):
        self.claims("flat-files")

    def test_launch_claims_on_sqlite(self):
        self.claims("sqlite")

    def claims_twice(self, backend: str) -> None:
        """A second launch, after the first worker was removed, finds its own claim."""
        self.project(backend)
        for _ in range(2):
            self.assertIsNone(worker_launch.claim(self.cfg, "RV-1", "rv1", "main", "Launched rv1."))
            self.assertEqual(self.subjects(), ["Claim RV-1 for rv1", "base"])
            self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_the_same_claim_again_succeeds_without_a_commit_on_flat_files(self):
        self.claims_twice("flat-files")

    def test_the_same_claim_again_succeeds_without_a_commit_on_sqlite(self):
        self.claims_twice("sqlite")

    def test_uncommitted_board_edits_are_not_swept_into_the_claim(self):
        self.project("sqlite")
        self.board.call("create", payload={"title": "[CORE-002] Another"})
        out, err = self.launch()
        self.assertIn("board/board.sqlite3 has uncommitted changes", err)
        self.assertEqual(self.subjects(), ["base"])


class ResumeClaimTest(ClaimBase):
    def claims(self, backend: str) -> None:
        self.project(backend)
        self.assert_claimed(backend, *self.resume_waiting_codex())

    def test_resume_claims_on_flat_files(self):
        self.claims("flat-files")

    def test_resume_claims_on_sqlite(self):
        self.claims("sqlite")


class ByHandTest(ClaimBase):
    def by_hand(self, named: bool) -> None:
        git(self.root, "checkout", "-qb", "side")  # why the claim fails
        out, err = self.launch()
        self.assertIn("could not claim RV-1", err)
        self.assertEqual(self.task()["status"], "To Do")
        done = self.run_printed(out)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.task()["status"], "In Progress")
        self.assertEqual("@rv1" in self.task()["body"], named)

    def test_the_printed_line_works_on_flat_files(self):
        self.project("flat-files")
        self.by_hand(named=True)

    def test_the_printed_line_works_on_sqlite(self):
        self.project("sqlite")
        self.by_hand(named=True)

    def test_the_printed_line_works_on_a_board_with_only_the_required_verbs(self):
        self.own_board()
        self.by_hand(named=False)

    def test_a_board_with_only_the_required_verbs_says_that_no_name_is_kept(self):
        self.own_board()
        out, err = self.launch()
        self.assertIn("the board gave no task file path for RV-1", err)
        self.assertIn("does not record the assignee", out)

    def test_the_line_after_a_failed_commit_does_not_repeat_the_note(self):
        self.project("flat-files")
        hook = self.root / ".git/hooks/pre-commit"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        out, err = self.launch()
        self.assertIn("could not claim", err)
        before = self.task()
        self.assertEqual(before["status"], "In Progress")
        self.assertEqual(self.run_printed(out).returncode, 0)
        self.assertEqual(self.task(), before)


if __name__ == "__main__":
    unittest.main()
