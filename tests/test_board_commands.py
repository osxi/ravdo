"""The board commands ravdo prints and runs at close-out, on flat-files and sqlite (RV-406).

Every command that `ravdo resume` prints is run as printed, in a shell, against the real board
executable. The second half has the board in a separate workflow repository (ADR-0009).
"""

import contextlib
import io
import os
import shutil
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import support
import test_worker_land as land
import test_worker_two_repositories as two
from ravdo import board_backend, config, flat_files, resume, worker_finish, worker_launch

git = land.git
FOLLOW_UP = "- [CORE-009] Later work | criterion: It works | milestone: m-1 | why: user\n"
HANDOFF = f"# RV-1: Slice\n\n## Follow-ups\n{FOLLOW_UP}\n## Commit\nabc\n\nHANDOFF COMPLETE\n"


def run_printed(command: str, where: Path) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not k.startswith("RAVDO_")}
    return subprocess.run(
        command,
        shell=True,
        cwd=where,
        env=env | support.SHARE_OFF,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=120,
    )


class PrintedByResumeTest(land.LandBase):
    def project(self, backend: str) -> None:
        toml = (self.root / "ravdo.toml").read_text()
        self.write(self.root, "ravdo.toml", f'{toml}[board]\nbackend = "{backend}"\n')
        self.board = board_backend.resolve(config.load(self.root))
        self.board.call("init", payload={"name": "demo", "prefix": "RV"})
        facts = {"title": "[CORE-001] Slice", "milestone": "m-1", "criteria": ["Works"]}
        self.board.call("create", payload={**facts, "body": "Text."})
        self.commit(self.root, "the board")
        self.tree = self.worker("feat/rv-1-slice")

    def owed(self) -> list[dict]:
        found = resume.collect(config.load(self.root))
        self.assertIsNotNone(found["owed"], found.get("owed_error"))
        return found["owed"]

    def settle(self, step: dict) -> None:
        done = run_printed(step["command"], self.root)
        self.assertEqual(done.returncode, 0, f"{step['command']}\n{done.stdout}{done.stderr}")

    def task(self) -> dict:
        return self.board.call("get", "RV-1")["task"]

    def merge(self) -> None:
        self.commit(self.tree, "work", more="x\n")
        git(self.root, "merge", "-q", "--no-ff", "--no-edit", "feat/rv-1-slice")

    def unclaimed(self, backend: str) -> None:
        self.project(backend)
        (step,) = self.owed()
        self.assertEqual(step["kind"], "unclaimed")
        self.assertNotIn("no assignee", step["reason"])
        self.settle(step)
        self.assertEqual(self.task()["status"], "In Progress")
        self.assertIn("@rv1", self.task()["body"])
        self.assertEqual(self.owed(), [])

    def test_the_claim_line_runs_on_flat_files(self):
        self.unclaimed("flat-files")

    @support.slow
    def test_the_claim_line_runs_on_sqlite(self):
        self.unclaimed("sqlite")

    def unclaimed_and_ready(self, backend: str) -> None:
        """The claim line leaves a checkout that the finish line printed beside it accepts."""
        self.project(backend)
        self.commit(self.tree, "work", more="x\n")
        self.write(self.tree, "reports/rv-1-handoff.md", HANDOFF.replace(FOLLOW_UP, "None.\n"))
        steps = self.owed()
        self.assertEqual([s["kind"] for s in steps], ["unclaimed", "handoff"])
        for step in steps:
            self.settle(step)
        self.assertTrue((self.root / "more.txt").is_file())
        self.assertEqual(self.task()["status"], "In Progress")

    @support.slow
    def test_a_claim_line_and_then_the_finish_line_run_on_flat_files(self):
        self.unclaimed_and_ready("flat-files")

    @support.slow
    def test_a_claim_line_and_then_the_finish_line_run_on_sqlite(self):
        self.unclaimed_and_ready("sqlite")

    def test_a_board_without_a_claim_verb_is_said_to_record_no_assignee(self):
        self.project("flat-files")
        with patch.object(worker_launch, "board_capabilities", return_value={"name": "own"}):
            (step,) = self.owed()
        self.assertIn("records no assignee", step["reason"])
        self.settle(step)
        self.assertEqual(self.task()["status"], "In Progress")

    def merged(self, backend: str) -> None:
        """Follow-ups, the close-out and Done: every line a merged task gets, one after another."""
        self.project(backend)
        self.merge()
        self.write(self.tree, "reports/rv-1-handoff.md", HANDOFF)
        self.assertEqual([s["kind"] for s in self.owed()], ["follow-ups", "merged"])
        self.settle(self.owed()[0])
        titles = [t["title"] for t in self.board.call("list")["tasks"]]
        self.assertIn("[CORE-009] Later work", titles)
        (finish,) = self.owed()
        self.assertIn("worker finish", finish["command"])
        self.settle(finish)
        self.assertFalse(self.tree.exists())
        (done,) = self.owed()
        self.assertIn("not Done", done["reason"])
        self.settle(done)
        self.assertEqual(self.task()["status"], "Done")
        self.assertEqual(git(self.root, "status", "--porcelain"), "")
        self.assertEqual(
            git(self.root, "log", "-1", "--format=%s").split()[:2], ["Record", "RV-1:"]
        )
        self.assertEqual(self.owed(), [])

    @support.slow
    def test_the_lines_for_a_merged_task_run_on_flat_files(self):
        self.merged("flat-files")

    @support.slow
    def test_the_lines_for_a_merged_task_run_on_sqlite(self):
        self.merged("sqlite")


class NoteInTheWorkflowTest(two.Base):
    FILES = {"flat-files": "board/tasks/RV-8.json", "sqlite": "board/board.sqlite3"}

    def project(self, backend: str, status: str = "In Progress") -> None:
        toml = self.workflow / "ravdo.toml"
        toml.write_text(f'{toml.read_text()}[board]\nbackend = "{backend}"\n')
        self.reload()
        self.board = board_backend.resolve(self.cfg)
        flat = flat_files.FlatFiles()
        flat.root = self.workflow if backend == "flat-files" else self.workflow / "seed"
        facts = {"title": "[CORE-008] Synthetic slice", "milestone": "m-1", "body": "Text."}
        task = flat_files.new_task({**facts, "status": status, "criteria": ["It works"]})
        flat.write(flat.tasks_dir / "RV-8.json", {**task, "id": "RV-8"})
        flat.write(flat.milestones_file, flat_files.STARTER_MILESTONES)
        if backend == "sqlite":
            self.board.call("import", "seed")
            shutil.rmtree(flat.root)
        git(self.workflow, "add", "-A")
        git(self.workflow, "commit", "-qm", "the board")
        git(self.workflow, "push", "-q")

    def task(self) -> dict:
        return self.board.call("get", "RV-8")["task"]

    def assert_noted(self, backend: str, status: str) -> None:
        task = self.task()
        note = f"Shipped in code commit {self.head(self.code)}."
        self.assertEqual(task["body"].count(note), 1, task["body"])
        self.assertTrue(task["body"].startswith("Text."), task["body"])
        self.assertEqual(resume.latest_note(task["body"]), note)
        self.assertEqual(task["status"], status)
        changed = git(self.workflow, "show", "--name-only", "--format=%s", "HEAD").split("\n")
        self.assertEqual(changed[0], "Close out RV-8: board and records")
        self.assertEqual([line for line in changed[1:] if line], [self.FILES[backend]])
        for repo in (self.code, self.workflow):
            self.assertEqual(git(repo, "status", "--porcelain"), "", repo.name)
            self.assertEqual(self.remote(repo), self.head(repo), repo.name)

    def finish(self) -> None:
        rc, out, err = self.run_worker("finish", "RV-8")
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn("could not note", err)

    def finished(self, backend: str) -> None:
        self.project(backend)
        self.finish()
        self.assert_noted(backend, "In Progress")
        (step,) = resume.collect(self.cfg)["owed"]
        done = run_printed(step["command"], self.code)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.task()["status"], "Done")
        self.assertEqual(git(self.workflow, "status", "--porcelain"), "")
        self.assertEqual(resume.collect(self.cfg)["owed"], [])

    def test_finish_notes_the_commit_on_flat_files(self):
        self.finished("flat-files")

    @support.slow
    def test_finish_notes_the_commit_on_sqlite(self):
        self.finished("sqlite")

    def stopped_after_the_note(self, backend: str) -> None:
        self.project(backend, status="Done")
        with (
            patch.object(worker_finish, "commit_board", side_effect=two.Killed),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(two.Killed),
        ):
            self.run_worker("finish", "RV-8")
        self.finish()
        self.assert_noted(backend, "Done")

    @support.slow
    def test_a_second_run_keeps_one_note_and_the_status_on_flat_files(self):
        self.stopped_after_the_note("flat-files")

    @support.slow
    def test_a_second_run_keeps_one_note_and_the_status_on_sqlite(self):
        self.stopped_after_the_note("sqlite")


class DoneByHandTest(unittest.TestCase):
    def line(self, backend: str) -> str:
        data = config.merge(config.DEFAULTS, {"board": {"backend": backend}})
        return worker_launch.done_by_hand(config.Config(support.REPO, data), "RV-1")

    def test_each_board_gets_a_line_it_can_run(self):
        self.assertEqual(self.line("backlog-md"), ".ravdo/ravdo backlog task edit RV-1 -s Done")
        for backend in ("flat-files", "sqlite", "cli-bridge"):
            with self.subTest(backend=backend):
                self.assertEqual(self.line(backend), ".ravdo/ravdo board update-status RV-1 Done")


if __name__ == "__main__":
    unittest.main()
