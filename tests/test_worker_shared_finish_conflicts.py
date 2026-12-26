"""`worker finish` with a shared main when both sides changed a file or one was rewritten (RV-410).

Also the project with a separate workflow repository, whose code lands by the same steps.
"""

import contextlib
import io
import unittest
from pathlib import Path
from unittest.mock import patch

import support
import test_worker_land as land
import test_worker_shared_finish as shared
import test_worker_two_repositories as two
from ravdo import records, worker_finish

git = support.git
TASK_FILE = shared.TASK_FILE
BOTH = land.TASK.replace("labels: []", "labels: [both]")


class ConflictTest(shared.SharedBase):
    def label_task(self, where: Path, label: str) -> None:
        text = (where / TASK_FILE).read_text()
        (where / TASK_FILE).write_text(text.replace("labels: []", f"labels: [{label}]"))

    def commit_label(self, where: Path, label: str) -> None:
        self.label_task(where, label)
        git(where, "commit", "-qam", f"label {label}")

    def resolve_task(self, bench: Path) -> None:
        (bench / TASK_FILE).write_text(BOTH)
        git(bench, "commit", "-qam", "Merge both")

    def test_a_board_edited_in_both_clones_is_left_to_a_person_and_lands_once_resolved(self):
        self.commit_label(self.other, "theirs")
        git(self.other, "push", "-q")
        self.commit_label(self.root, "mine")
        tips = self.tips()
        with self.stubbed():
            err = self.refused()
        self.assertEqual(self.full_checks(), 0)
        self.assertIn(str(self.bench), err)
        self.assertIn(TASK_FILE, err)
        self.assertEqual(self.tips(), tips)
        with self.stubbed():
            self.assertIn("still open", self.refused())
        self.resolve_task(self.bench)
        self.other_claims()
        with self.stubbed(self.other_lands_code()):
            self.ok()
        self.assert_landed("backlog/other.txt", "other1.txt")
        self.assertEqual((self.root / TASK_FILE).read_text(), BOTH)

    def test_a_conflict_with_the_slice_is_resolved_beside_the_checkout(self):
        self.commit(self.wt, "slice side", state="GOOD slice\n")
        self.other_pushes("their side", state="GOOD theirs\n")
        with self.stubbed():
            self.assertIn("state.txt", self.refused())
        self.commit(self.bench, f"Merge branch '{land.BRANCH}'", state="GOOD both\n")
        with self.stubbed():
            self.ok()
        self.assert_landed()
        self.assertEqual((self.root / "state.txt").read_text(), "GOOD both\n")

    def test_a_worker_note_on_the_task_file_keeps_the_coordinators_side(self):
        self.commit_label(self.wt, "worker")
        self.commit_label(self.other, "theirs")
        git(self.other, "push", "-q")
        with self.stubbed():
            self.ok()
        self.assert_landed()
        self.assertIn("labels: [theirs]", (self.root / TASK_FILE).read_text())

    def test_so_it_does_when_the_coordinator_edits_the_task_here_during_the_check(self):
        self.commit_label(self.wt, "worker")
        with self.stubbed(lambda: self.commit_label(self.root, "mine")):
            self.ok()
        self.assert_landed()
        self.assertEqual(self.full_checks(), 1)
        self.assertIn("labels: [mine]", (self.root / TASK_FILE).read_text())

    def test_an_unpushed_board_edit_is_not_dropped_for_one_that_came_during_the_check(self):
        """The slice's merge holds it too, and there a task file gives way to the branch's."""
        self.commit_label(self.root, "mine")

        def theirs():
            self.commit_label(self.other, "theirs")
            git(self.other, "push", "-q")

        with self.stubbed(theirs):
            self.assertIn(TASK_FILE, self.refused())
        self.resolve_task(self.bench)
        with self.stubbed():
            self.ok()
        self.assert_landed()
        self.assertEqual((self.root / TASK_FILE).read_text(), BOTH)

    def test_a_board_conflict_after_the_slice_landed_is_resolved_the_same_way(self):
        self.commit_label(self.other, "theirs")
        real = worker_finish.keep_handoff

        def keep(*args):
            git(self.other, "pull", "-q", "--no-rebase", "--no-edit")
            git(self.other, "push", "-q")
            self.label_task(self.root, "mine")
            return real(*args)

        with self.stubbed(), patch.object(worker_finish, "keep_handoff", keep):
            self.assertIn(str(self.board_bench), self.refused())
        self.assertFalse(self.wt.exists())
        self.resolve_task(self.board_bench)
        with self.stubbed():
            self.ok()
        self.assert_landed()
        self.assertEqual((self.root / TASK_FILE).read_text(), BOTH)

    def test_a_local_branch_rewritten_during_the_check_stops(self):
        self.claims_here()
        with self.stubbed(lambda: git(self.root, "reset", "-q", "--hard", "HEAD^")):
            self.assertIn("rewritten", self.refused())
        self.assert_untouched()

    def test_a_remote_branch_rewritten_during_the_check_stops(self):
        self.other_lands_code()()
        with self.stubbed(lambda: git(self.remote, "update-ref", "refs/heads/main", self.start)):
            self.assertIn("rewritten", self.refused())
        self.assert_untouched()


@support.slow
class LinkedTest(two.Base):
    """With a separate workflow repository the code goes out once, in the land step. The fast suite
    has two clones of both repositories in test_worker_shared_linked.py."""

    def setUp(self):
        super().setUp()
        with contextlib.redirect_stdout(io.StringIO()):
            records.main(["sync"], self.cfg, "RV")
        git(self.workflow, "add", "-A")
        git(self.workflow, "commit", "-qm", "index")
        git(self.workflow, "push", "-q")

    def reload(self, push: bool = True, **tables) -> None:
        super().reload(push, policy={"push_after_integrate": push, "shared_main": True}, **tables)

    def add_code(self, repo: Path, name: str) -> None:
        (repo / name).write_text("x\n")
        git(repo, "add", name)
        git(repo, "commit", "-qm", "Add another file")

    def test_the_code_lands_on_the_other_clones_work_and_names_no_task(self):
        other = self.tmp / "other"
        git(self.tmp, "clone", "-q", str(self.code.parent / "code.git"), str(other))
        two.identity(other)
        self.add_code(other, "c.txt")
        git(other, "push", "-q")
        self.add_code(self.code, "d.txt")
        self.ok("finish", "RV-8")
        for repo in (self.code, self.workflow):
            self.assertEqual(self.remote(repo), self.head(repo), repo.name)
        for name in ("b.txt", "c.txt", "d.txt"):
            self.assertTrue((self.code / name).is_file(), name)
        self.assert_no_private_text(self.code)
        self.assertFalse(self.wt.exists())
        note = f"Shipped in code commit {self.head(self.code)}."
        self.assertEqual((self.workflow / two.TASK_FILE).read_text().count(note), 1)


if __name__ == "__main__":
    unittest.main()
