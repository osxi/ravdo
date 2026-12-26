"""The other half of the stops in test_worker_shared_finish_stops.py (RV-410, AC 2)."""

import unittest

import support
import test_worker_shared_finish_stops as stops


@support.slow
class OddStopsTest(stops.EveryStopBase):
    first = 1

    def test_a_stop_before_any_odd_step_is_completed(self):
        self.stop_before_each()


if __name__ == "__main__":
    unittest.main()
