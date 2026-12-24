"""`worker finish` across two repositories, stopped before every one of its steps (RV-372, AC 3).

A module of its own, so that the runner does it beside test_worker_two_repositories.py.
"""

import unittest

import support  # noqa: F401
import test_worker_two_repositories as two
from support import slow


@slow
class EveryStopTest(two.RerunBase):
    def test_a_stop_before_any_step_is_completed(self):
        count = len(self.steps())
        self.assertGreater(count, 20, "the steps are no longer seen")
        self.stopped_and_run_again(range(count))


if __name__ == "__main__":
    unittest.main()
