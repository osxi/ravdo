"""Stale-lock recovery in the board SDK lock (RV-77)."""

import os
import unittest
from pathlib import Path
from unittest import mock

import support
from ravdo import board_sdk


def board(root: Path) -> board_sdk.Board:
    with mock.patch.dict(os.environ, {"RAVDO_ROOT": str(root)}):
        return board_sdk.Board()


def age(path: Path, seconds: float) -> None:
    import time

    then = time.time() - seconds
    os.utime(path, (then, then))


class StaleLockTest(unittest.TestCase):
    def setUp(self):
        self.root = support.mkdtemp()
        self.lock = self.root / ".board.lock"
        self.board = board(self.root)

    def test_reclaims_a_lock_older_than_the_stale_age(self):
        self.lock.mkdir()
        age(self.lock, board_sdk.STALE_LOCK_SECONDS + 5)
        with self.board.lock(wait=0.5):
            self.assertTrue(self.lock.is_dir())
        self.assertFalse(self.lock.exists())

    def test_keeps_a_fresh_lock(self):
        self.lock.mkdir()
        with self.assertRaises(board_sdk.Failure):
            with self.board.lock(wait=0.1):
                self.fail("took a fresh lock")
        self.assertTrue(self.lock.is_dir())

    def test_stale_age_is_sixty_seconds(self):
        self.assertEqual(board_sdk.STALE_LOCK_SECONDS, 60)

    def test_release_tolerates_a_lock_already_gone(self):
        with self.board.lock():
            self.lock.rmdir()


if __name__ == "__main__":
    unittest.main()
