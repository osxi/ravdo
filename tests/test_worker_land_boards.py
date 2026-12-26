"""`worker finish` and a board commit during its check, on the bundled flat-files and sqlite boards
(RV-404). Beside test_worker_land_moved.py, which has the same for backlog-md."""

import unittest

import test_worker_land as land
from ravdo import board_backend, config, worker_finish


class BoardMovesTest(land.LandBase):
    real = False

    def moved(self, backend: str) -> None:
        toml = (self.root / "ravdo.toml").read_text()
        self.write(self.root, "ravdo.toml", f'{toml}[board]\nbackend = "{backend}"\n')
        board = board_backend.resolve(config.load(self.root))
        board.call("init", payload={"name": "demo", "prefix": "RV"})
        for n in (1, 2):
            facts = {"title": f"[CORE-00{n}] Slice {n}", "milestone": "m-1", "criteria": ["Works"]}
            board.call("create", payload=facts)
        self.commit(self.root, "the board")
        land.git(self.wt, "merge", "-q", "main")
        self.commit(self.wt, "work", more="x\n")

        def edit():
            board.call("claim", "RV-2", "@rv2")
            land.git(self.root, "commit", "-qam", "Claim RV-2 for rv2")

        with self.during("check", edit):
            out = self.ok()
        self.assertEqual(self.ran.count("check --full"), 1)
        self.assertIn("quick steps (only board or records files changed)", out)
        self.assertTrue((self.root / "more.txt").is_file())
        self.assertEqual(board.call("get", "RV-2")["task"]["status"], "In Progress")

    def test_a_board_commit_gets_the_quick_steps_on_flat_files(self):
        self.moved("flat-files")

    def test_a_board_commit_gets_the_quick_steps_on_sqlite(self):
        self.moved("sqlite")


class PathsTest(unittest.TestCase):
    def test_a_push_of_a_board_that_is_one_file_needs_no_ci_wait(self):
        paths = ["board/board.sqlite3", "docs/records"]
        self.assertTrue(worker_finish.docs_only(["board/board.sqlite3"], paths))
        for other in ("board/board.sqlite3-wal", "board/board.sqlite3x", "board/tool.py"):
            self.assertFalse(worker_finish.docs_only([other], paths), other)


if __name__ == "__main__":
    unittest.main()
