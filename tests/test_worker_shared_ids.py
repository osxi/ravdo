"""`worker finish` with a shared main when two clones gave one id to two items (RV-413).

The rules for a line are in test_renumber.py and test_renumber_tasks.py; here two clones race.
"""

import contextlib
import io
import unittest
from pathlib import Path
from unittest.mock import patch

import support
import test_renumber_tasks as tasks
import test_worker_shared_finish as shared
from ravdo import board, config, records, renumber, worker_shared_ids

git = support.git
INDEX = tasks.INDEX


class IdsBase(shared.SharedBase):
    def task(self, number: int, title: str, **facts) -> tuple[str, str]:
        return (
            f"backlog/tasks/rv-{number} - {tasks.slug(title)}.md",
            tasks.backlog_task(number, title, **facts),
        )

    def add_task(self, where: Path, number: int, title: str, **facts) -> str:
        rel, text = self.task(number, title, **facts)
        self.write(where, rel, text)
        return self.commit(where, f"Add {title}")

    def add_record(self, where: Path, kind: str, title: str, commit: bool = True) -> str:
        with contextlib.redirect_stdout(io.StringIO()):
            path = records.new(kind, title, config.load(where))
        if commit:
            self.commit(where, f"Add {title}")
        return path.relative_to(where).as_posix()

    def push_other(self) -> None:
        git(self.other, "pull", "-q", "--no-rebase", "--no-edit")
        git(self.other, "push", "-q")

    def other_adds(self, number: int, title: str, **facts):
        def add() -> None:
            git(self.other, "pull", "-q", "--no-rebase", "--no-edit")
            self.add_task(self.other, number, title, **facts)
            git(self.other, "push", "-q")

        return add

    def titles(self) -> dict[str, str]:
        found = board.load(config.load(self.root))
        return {task["id"]: task["title"] for task in found.values()}

    def assert_board(self, **titles: str) -> None:
        """The landed board has these tasks and no problem, and `records check` passes."""
        wanted = {f"RV-{key[1:]}": title for key, title in titles.items()}
        self.assertEqual(self.titles(), {"RV-8": "[CORE-008] Synthetic slice", **wanted})
        self.assertEqual(board.duplicate_roadmap_ids(board.load(config.load(self.root))), {})
        self.assertEqual(records.validate(config.load(self.root)), [])

    def assert_same_as_theirs(self, rel: str) -> None:
        self.assertEqual((self.root / rel).read_bytes(), (self.other / rel).read_bytes())


class BacklogTest(IdsBase):
    def test_records_and_tasks_of_two_clones_land_with_ids_of_their_own(self):
        """The records index conflicts too, and no person is asked about it."""
        self.other_adds(9, "[CORE-009] Theirs")()
        theirs = self.add_record(self.other, "cdr", "Theirs")
        self.push_other()
        self.add_task(self.root, 9, "[CORE-009] Ours")
        self.add_record(self.root, "cdr", "Ours", commit=False)
        self.commit(self.root, "Decide", backlog__note="RV-9 follows CDR-0001.\n")
        with self.stubbed():
            out = self.ok()
        self.assert_landed("docs/records/cdr/0002-ours.md")
        self.assert_board(t9="[CORE-009] Theirs", t10="[CORE-010] Ours")
        for change in ("RV-9 -> RV-10", "CORE-009 -> CORE-010", "CDR-0001 -> CDR-0002"):
            self.assertEqual(out.count(f"renumbered: {change}\n"), 1, out)
        self.assertEqual((self.root / "backlog/note.txt").read_text(), "RV-10 follows CDR-0002.\n")
        self.assert_same_as_theirs(theirs)
        self.assert_same_as_theirs(self.task(9, "[CORE-009] Theirs")[0])
        self.assertEqual(self.full_checks(), 1)

    @support.slow
    def test_a_number_that_is_taken_during_the_check_is_given_up_again(self):
        self.other_adds(9, "[CORE-009] Theirs")()
        self.add_task(self.root, 9, "[CORE-009] Ours")
        self.commit(self.root, "note", backlog__note="See RV-9.\n")
        with self.stubbed(self.other_adds(10, "[CORE-010] Theirs too")):
            out = self.ok()
        self.assert_landed()
        self.assert_board(
            t9="[CORE-009] Theirs", t10="[CORE-010] Theirs too", t11="[CORE-011] Ours"
        )
        self.assertIn("renumbered: RV-10 -> RV-11", out)
        self.assertEqual((self.root / "backlog/note.txt").read_text(), "See RV-11.\n")
        self.assertEqual(self.full_checks(), 1)

    @support.slow
    def test_two_tasks_with_one_id_and_one_title_are_kept_apart(self):
        self.other_adds(9, "[CORE-009] Same", status="Done")()
        self.add_task(self.root, 9, "[CORE-009] Same")
        with self.stubbed():
            self.ok()
        self.assert_landed(*(self.task(n, f"[CORE-0{n:02}] Same")[0] for n in (9, 10)))
        self.assert_board(t9="[CORE-009] Same", t10="[CORE-010] Same")

    @support.slow
    def test_the_slice_brings_a_record_whose_number_is_taken(self):
        self.add_record(self.other, "cdr", "Theirs")
        self.push_other()
        mine = self.add_record(self.wt, "cdr", "Slice", commit=False)
        self.commit(self.wt, "decide", docs__page="CDR-0001\n")
        with self.stubbed():
            self.ok()
        self.assert_landed(mine.replace("0001", "0002"))
        self.assertEqual((self.root / "docs/page.txt").read_text(), "CDR-0002\n")
        self.assertEqual(records.validate(config.load(self.root)), [])

    @support.slow
    def test_an_index_conflict_without_a_clash_needs_nobody(self):
        paths = [self.add_record(self.other, "adr", title) for title in ("One", "Two")]
        self.push_other()
        git(self.root, "pull", "-q")
        for where, rel in zip((self.other, self.root), paths, strict=True):
            text = (where / rel).read_text()
            self.write(where, rel, text.replace("proposed", "accepted"))
            with contextlib.redirect_stdout(io.StringIO()):
                records.sync(config.load(where))
            self.commit(where, "accept")
        self.push_other()
        settled, real = [], worker_shared_ids.Ids.settle_generated

        def settle(bench, unmerged):
            settled.append(unmerged)
            return real(bench, unmerged)

        with self.stubbed(), patch.object(worker_shared_ids.Ids, "settle_generated", settle):
            self.ok()
        self.assertIn(INDEX, settled, "the merge has the conflict this is about")
        self.assert_landed()
        self.assertEqual(records.validate(config.load(self.root)), [])
        self.assertEqual((self.root / INDEX).read_text().count("(accepted)"), 2)

    @support.slow
    def test_an_index_conflict_beside_another_leaves_only_the_other_to_a_person(self):
        self.add_record(self.other, "cdr", "Theirs")
        self.other_pushes("their side", state="GOOD theirs\n")
        self.add_record(self.wt, "cdr", "Slice")
        self.commit(self.wt, "slice side", state="GOOD slice\n")
        with self.stubbed():
            err = self.refused()
        self.assertIn("state.txt", err)
        self.assertNotIn(INDEX, err)
        self.commit(self.bench, "Merge both", state="GOOD both\n")
        with self.stubbed():
            self.ok()
        self.assert_landed("docs/records/cdr/0002-slice.md")
        self.assertEqual(records.validate(config.load(self.root)), [])

    @support.slow
    def test_a_branch_from_before_the_renumbering_follows_it(self):
        self.add_task(self.root, 9, "[CORE-009] Ours")
        self.add_task(self.root, 7, "[CORE-007] Later slice")
        late = self.root.parent / "late"
        git(self.root, "worktree", "add", "-qb", "feat/rv-7-late", str(late), "main")
        self.commit(late, "work", docs__late="See RV-9 and CORE-009.\n")
        self.other_adds(9, "[CORE-009] Theirs")()
        with self.stubbed():
            self.ok()
        with self.stubbed():
            out = self.ok("RV-7")
        self.assertIn("renumbered: RV-9 -> RV-10", out)
        self.assertEqual((self.root / "docs/late.txt").read_text(), "See RV-10 and CORE-010.\n")
        self.assertEqual(self.tips()[0], self.tips()[1])

    @support.slow
    def test_an_id_with_a_worker_stops_and_nothing_lands(self):
        self.other_adds(9, "[CORE-009] Theirs")()
        remote = self.head(self.other)
        self.add_task(self.root, 9, "[CORE-010] Ours", status="In Progress")
        local = self.head(self.root)
        with self.stubbed():
            err = self.refused()
        self.assertIn("RV-9", err)
        self.assertIn("In Progress", err)
        self.assertEqual(self.tips(), (remote, local))
        self.assertTrue(self.wt.exists())
        self.assertFalse(self.bench.exists())
        self.assertEqual(self.full_checks(), 0)

    @support.slow
    def test_a_line_that_could_mean_either_is_listed_and_kept(self):
        self.other_adds(9, "[CORE-009] Theirs")()
        self.other_pushes("note", backlog__note="See RV-9.\n")
        self.add_task(self.root, 9, "[CORE-009] Ours")
        self.commit(self.root, "note", backlog__note="See RV-9.\n")
        with self.stubbed():
            out = self.ok()
        self.assertIn("check by hand", out)
        self.assertIn("backlog/note.txt: See RV-9.", out)
        self.assertEqual((self.root / "backlog/note.txt").read_text(), "See RV-9.\n")

    @support.slow
    def test_a_task_of_the_close_out_commit_is_renumbered_there(self):
        self.other_adds(9, "[CORE-009] Theirs")()
        rel, text = self.task(9, "[CORE-009] Ours")
        self.write(self.root, rel, text)
        with self.stubbed():
            self.assertIn("renumbered: RV-9 -> RV-10", self.ok())
        self.assert_landed()
        self.assert_board(t9="[CORE-009] Theirs", t10="[CORE-010] Ours")


FLAT = {path: text for path, text in shared.FILES.items() if not path.startswith("backlog/")} | {
    "ravdo.toml": shared.FILES["ravdo.toml"] + '[board]\nbackend = "flat-files"\n',
    ".gitignore": shared.FILES[".gitignore"] + "/.board.lock/\n",
    "board/milestones.json": '[\n  {\n    "id": "m-1",\n    "title": "One"\n  }\n]\n',
    "board/tasks/RV-8.json": tasks.flat_task(8, "[CORE-008] Synthetic slice"),
}


class FlatFilesTest(IdsBase):
    """One file name for two tasks: git alone would call it a conflict."""

    board, files = "flat-files", FLAT

    def task(self, number: int, title: str, **facts) -> tuple[str, str]:
        return f"board/tasks/RV-{number}.json", tasks.flat_task(number, title, **facts)

    @support.slow
    def test_the_unpushed_task_gets_the_next_id_and_file(self):
        self.other_adds(9, "[CORE-009] Theirs")()
        self.add_task(self.root, 9, "[CORE-009] Ours")
        self.add_task(self.root, 10, "[CORE-010] Waiting", deps=("RV-9",))
        with self.stubbed():
            out = self.ok()
        self.assert_landed("board/tasks/RV-11.json")
        self.assert_board(t9="[CORE-009] Theirs", t10="[CORE-010] Waiting", t11="[CORE-011] Ours")
        self.assertIn("renumbered: RV-9 -> RV-11", out)
        self.assert_same_as_theirs("board/tasks/RV-9.json")
        found = board.load(config.load(self.root))
        self.assertEqual(found["RV-10"]["dependencies"], ["RV-11"])
        self.assertFalse([name for name in self.on_remote() if "unpushed" in name])

    @support.slow
    def test_it_does_not_come_twice_when_everything_moves_during_the_check(self):
        """The other clone takes the number that was just picked, and one more task is made here."""
        self.other_adds(9, "[CORE-009] Theirs")()
        self.add_task(self.root, 9, "[CORE-009] Ours")

        def both() -> None:
            self.other_adds(10, "[CORE-010] Theirs too")()
            self.add_task(self.root, 12, "[CORE-012] One more", deps=("RV-9",))

        with self.stubbed(both):
            self.ok()
        self.assert_landed()
        self.assert_board(
            t9="[CORE-009] Theirs",
            t10="[CORE-010] Theirs too",
            t12="[CORE-012] One more",
            t13="[CORE-013] Ours",
        )
        found = board.load(config.load(self.root))
        self.assertEqual(found["RV-12"]["dependencies"], ["RV-13"])
        self.assertFalse([name for name in self.on_remote() if "unpushed" in name])

    def edit_ours(self) -> None:
        self.add_task(self.root, 9, "[CORE-009] Ours", status="Done")

    def resolve_and_finish(self, now: int) -> None:
        """What a person does with the edit that finish left in its worktree."""
        (self.bench / "board/tasks/RV-9-unpushed.json").unlink(missing_ok=True)
        self.write(self.bench, *self.task(now, f"[CORE-0{now:02}] Ours", status="Done"))
        self.commit(self.bench, "Merge the edit")
        with self.stubbed():
            self.ok()
        found = board.load(config.load(self.root))
        self.assertEqual([found[i]["status"] for i in ("RV-9", f"RV-{now}")], ["To Do", "Done"])
        self.assert_same_as_theirs("board/tasks/RV-9.json")

    @support.slow
    def test_an_edit_of_it_during_the_check_never_reaches_the_pushed_task(self):
        self.other_adds(9, "[CORE-009] Theirs")()
        self.add_task(self.root, 9, "[CORE-009] Ours")
        with self.stubbed(self.edit_ours):
            err = self.refused()
        self.assertIn("board/tasks/RV-9-unpushed.json", err)
        self.resolve_and_finish(10)

    @support.slow
    def test_nor_does_an_edit_between_the_push_and_the_local_move(self):
        self.other_adds(9, "[CORE-009] Theirs")()
        self.add_task(self.root, 9, "[CORE-009] Ours")
        real = worker_shared_ids.shared_main.push
        left = [self.edit_ours]

        def push(*args):
            done = real(*args)
            if left:
                left.pop()()
            return done

        with self.stubbed(), patch.object(worker_shared_ids.shared_main, "push", push):
            self.assertIn("board/tasks/RV-9-unpushed.json", self.refused())
        self.resolve_and_finish(10)

    @support.slow
    def test_an_id_that_is_pushed_while_a_person_resolves_stays_with_the_pushed_task(self):
        self.add_task(self.root, 9, "[CORE-009] Ours")
        self.other_pushes("their side", state="GOOD theirs\n")
        self.commit(self.wt, "slice side", state="GOOD slice\n")
        with self.stubbed():
            self.assertIn("state.txt", self.refused())
        self.commit(self.bench, "Merge both", state="GOOD both\n")
        self.other_adds(9, "[CORE-009] Theirs")()
        with self.stubbed():
            self.assertIn("renumbered: RV-9 -> RV-10", self.ok())
        self.assert_landed("board/tasks/RV-10.json")
        self.assert_board(t9="[CORE-009] Theirs", t10="[CORE-010] Ours")
        self.assert_same_as_theirs("board/tasks/RV-9.json")
        self.assertEqual((self.root / "state.txt").read_text(), "GOOD both\n")
        self.assertFalse([name for name in self.on_remote() if "unpushed" in name])

    @support.slow
    def test_a_file_that_is_no_task_is_still_left_to_a_person(self):
        self.other_pushes("page", docs__records__page="theirs\n")
        self.commit(self.root, "page", docs__records__page="ours\n")
        with self.stubbed():
            self.assertIn("docs/records/page.txt", self.refused())


class LinkedTest(unittest.TestCase):
    def test_the_code_repository_of_a_linked_project_has_no_ids(self):
        bench = object.__new__(worker_shared_ids.Ids)
        bench.main, bench.has_aside = type("Linked", (), {"linked": True})(), False
        with patch.object(renumber, "run", side_effect=AssertionError("it was called")):
            bench.renumber("theirs")
        with bench.apart("commit") as what:
            self.assertEqual((what, bench.strategy), ("commit", ()))
        self.assertEqual(bench.settle_generated("a.txt"), "a.txt")


if __name__ == "__main__":
    unittest.main()
