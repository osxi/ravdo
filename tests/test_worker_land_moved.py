"""`worker finish` when the base branch moves during the check, on a conflict and after a stop.

Beside test_worker_land.py, so that the runner does both at once. A test that acts `during` a
subcommand records that subcommand and does not run it, unless its class says so.
"""

import unittest
from unittest.mock import patch

import support
import test_worker_land as land
from ravdo import config, cpu_share, worker_common, worker_state

git = land.git


class Base(land.LandBase):
    real = False


class MovedBaseTest(Base):
    def claim(self):
        self.commit(self.root, "Claim RV-9", backlog__note="claimed\n")

    def code(self, n: int):
        return lambda: self.commit(self.root, f"code {n}", **{f"main{n}": "x\n"})

    def count(self, verb: str) -> int:
        return self.ran.count(verb)

    def test_a_board_only_move_gets_the_quick_steps(self):
        self.commit(self.wt, "work", more="x\n")
        with self.during("check", self.claim):
            out = self.ok()
        self.assertEqual(self.count("check --full"), 1)
        self.assertIn("== privacy scan", out)
        self.assertTrue((self.root / "more.txt").is_file())
        self.assertTrue((self.root / "backlog/note.txt").is_file())
        self.assertEqual(
            git(self.root, "log", "--first-parent", "--format=%s").splitlines(),
            ["Merge branch 'feat/rv-8-slice'", "Claim RV-9", "base"],
        )

    def test_a_board_that_the_quick_steps_refuse_does_not_land_the_slice(self):
        self.commit(self.wt, "work", more="x\n")

        def bad():
            address = "someone" + "@" + "mail.test"
            self.commit(self.root, "note", backlog__note=f"{address}\n")

        with self.during("check", bad):
            self.assertIn("privacy scan failed", self.refused())
        self.assertFalse((self.root / "more.txt").exists())

    def test_a_code_move_gets_one_new_full_check(self):
        self.commit(self.wt, "work", more="x\n")
        with self.during("check", self.code(1), self.claim):
            self.ok()
        self.assertEqual(self.count("check --full"), 2)
        for name in ("more.txt", "main1.txt", "backlog/note.txt"):
            self.assertTrue((self.root / name).is_file(), name)

    def test_a_second_code_move_stops(self):
        self.commit(self.wt, "work", more="x\n")
        with self.during("check", self.code(1), self.code(2)):
            self.assertIn("moved again", self.refused())
        self.assertEqual(self.count("check --full"), 2)
        self.assertFalse((self.root / "more.txt").exists())
        self.assert_nothing_left()

    def test_code_moved_into_the_board_folder_is_a_code_move(self):
        self.commit(self.root, "a file", lib="one\ntwo\nthree\n")
        self.commit(self.wt, "work", more="x\n")

        def rename():
            git(self.root, "mv", "lib.txt", "backlog/lib.txt")
            git(self.root, "commit", "-qm", "rename")

        with self.during("check", rename):
            self.ok()
        self.assertEqual(self.count("check --full"), 2)

    def test_a_rewritten_base_branch_stops(self):
        self.commit(self.root, "to be dropped", dropped="x\n")
        git(self.wt, "merge", "-q", "main")
        self.commit(self.wt, "work", more="x\n")
        with self.during("check", lambda: git(self.root, "reset", "-q", "--hard", "HEAD^")):
            self.assertIn("rewritten", self.refused())
        self.assertFalse((self.root / "dropped.txt").exists())

    def test_another_branch_checked_out_meanwhile_stops(self):
        self.commit(self.wt, "work", more="x\n")
        with self.during("check", lambda: git(self.root, "checkout", "-qb", "side")):
            self.assertIn("main", self.refused())
        self.assertEqual(git(self.root, "log", "--format=%s", "side").split(), ["base"])

    def test_an_edit_in_the_way_is_kept_and_stops_the_landing(self):
        self.commit(self.wt, "work", state="GOOD work\n")
        with self.during("check", lambda: self.write(self.root, "state.txt", "GOOD edit\n")):
            self.assertIn("state.txt", self.refused())
        self.assertEqual((self.root / "state.txt").read_text(), "GOOD edit\n")

    def test_uncommitted_board_edits_do_not_stop_the_landing(self):
        self.commit(self.wt, "work", more="x\n")
        with self.during("check", lambda: self.write(self.root, "backlog/new.md", "n\n")):
            self.ok()
        self.assertEqual(git(self.root, "status", "--porcelain"), "")


class ConflictTest(Base):
    def conflict(self) -> str:
        self.commit(self.wt, "work", state="GOOD worker\n")
        self.commit(self.root, "main side", state="GOOD main\n")
        base = self.head(self.root)
        err = self.refused()
        self.assertIn("unmerged", err)
        self.assertIn(str(self.bench), err)
        self.assertEqual(self.head(self.root), base)
        self.assertEqual(git(self.root, "status", "--porcelain"), "")
        return base

    def resolve(self) -> str:
        return self.commit(self.bench, "Merge branch 'feat/rv-8-slice'", state="GOOD both\n")

    def test_a_conflict_is_resolved_in_the_worktree_and_checked_there(self):
        self.conflict()
        self.assertIn("still open", self.refused())
        made = self.resolve()
        self.ok()
        self.assertEqual(self.head(self.root), made)
        self.assert_nothing_left()

    def test_a_resolution_survives_a_board_commit_during_the_check(self):
        self.conflict()
        self.resolve()
        with self.during("check", lambda: self.commit(self.root, "claim", backlog__n="n\n")):
            self.ok()
        self.assertEqual(self.ran.count("check --full"), 1)
        self.assertEqual((self.root / "state.txt").read_text(), "GOOD both\n")
        self.assertTrue((self.root / "backlog/n.txt").is_file())

    def test_a_rewritten_base_branch_says_how_to_start_over(self):
        self.conflict()
        self.resolve()
        git(self.root, "reset", "-q", "--hard", "HEAD^")
        err = self.refused()
        self.assertIn("rewritten", err)
        self.assertIn("worktree remove --force", err)
        self.assertTrue(self.bench.exists())

    @support.slow
    def test_a_resolution_that_fails_the_check_stays_for_another_try(self):
        self.conflict()
        self.commit(self.bench, "resolved", state="BAD\n")
        self.assertIn("check --full failed", self.refused())
        self.assertTrue(self.bench.exists())
        self.commit(self.bench, "repair", state="GOOD both\n")
        self.ok()
        self.assertEqual((self.root / "state.txt").read_text(), "GOOD both\n")

    def test_a_resolution_of_an_older_branch_is_not_dropped_silently(self):
        self.conflict()
        self.resolve()
        self.commit(self.wt, "more work", more="x\n")
        err = self.refused()
        self.assertIn("worktree remove --force", err)
        self.assertTrue(self.bench.exists())
        git(self.root, "worktree", "remove", "--force", str(self.bench))
        self.assertIn("unmerged", self.refused())


class SubfolderTest(land.LandBase):
    """A project that is not at the top of its repository."""

    @support.slow
    def test_the_project_and_its_board_are_found_below_the_top(self):
        app = self.root / "app"
        app.mkdir()
        for name in ("ravdo.toml", "state.txt", "backlog", "docs"):
            git(self.root, "mv", name, "app/")
        git(self.root, "rm", "-q", ".ravdo")
        (app / ".ravdo").symlink_to(support.REPO / "framework")
        self.commit(self.root, "move")
        git(self.wt, "merge", "-q", "main")
        self.commit(self.wt, "work", app__more="x\n")
        load = config.load
        with (
            patch.object(config, "load", lambda root, flow=None: load(
                app if root == self.root else root, flow)),
            self.during("check", lambda: self.commit(self.root, "claim", app__backlog__n="n\n")),
        ):  # fmt: skip
            self.ok()
        self.assertEqual(self.ran.count("check --full"), 1)
        self.assertTrue((app / "more.txt").is_file())
        self.assertTrue((app / "reports/check/result.json").is_file())


class RerunTest(Base):
    @support.slow
    def test_what_a_killed_run_left_is_replaced(self):
        self.commit(self.wt, "work", more="x\n")
        self.bench.parent.mkdir(parents=True)
        git(self.root, "worktree", "add", "-q", "--detach", str(self.bench), "main")
        self.write(self.bench, "state.txt", "BAD\n")
        self.ok()
        self.assertEqual((self.root / "state.txt").read_text(), "GOOD\n")
        self.assert_nothing_left()

    @unittest.skipIf(cpu_share.fcntl is None, "no file locks here")
    def test_a_second_finish_is_refused_while_one_runs(self):
        self.commit(self.wt, "work", more="x\n")
        seen = []
        with self.during("check", lambda: seen.append(self.run_finish())):
            self.ok()
        self.assertEqual(seen[0][0], 1)
        self.assertIn("another `worker finish`", seen[0][2])

    def test_a_worker_is_not_mistaken_for_the_temporary_worktree(self):
        self.commit(self.wt, "work", more="x\n")
        found = []
        cfg = config.load(self.root)

        def look():
            found.append(worker_common.find_worker(cfg, "RV-8")[1])
            found.append(worker_state.records(self.root))

        with self.during("check", look):
            self.ok()
        self.assertEqual(found, [self.wt, []])


if __name__ == "__main__":
    unittest.main()
