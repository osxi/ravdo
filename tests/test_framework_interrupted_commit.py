"""Every step of `framework commit`, killed (RV-431).

The steps of `pin` and the other cases are in test_framework_interrupted.py.
"""

import unittest

import test_framework_interrupted as interrupted
from support import slow


class InterruptedCommitTest(interrupted.EveryStepBase):
    @slow
    def test_every_step_of_commit_can_be_finished_and_undone(self):
        self.in_place()
        self.every_step("commit")


if __name__ == "__main__":
    unittest.main()
