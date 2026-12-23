"""RV-366: how budget_runner puts pytest reports into the time report. Needs no pytest."""

import importlib.util
import unittest

import support

SPEC = importlib.util.spec_from_file_location(
    "budget_runner", support.REPO / "framework" / "presets" / "python" / "budget_runner.py"
)
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


class MergeTest(unittest.TestCase):
    def test_a_renamed_report_is_timed_under_the_collected_id(self):
        # pytest-xdist's `--dist loadgroup` renames a grouped test to `id@group` in its worker.
        found = {"t.py::test_a": None, "t.py::test_b[x@y]": None}
        phases = {
            "t.py::test_a@group": {"setup": 0.25, "call": 0.5},
            "t.py::test_b[x@y]": {"call": 1.0},
        }
        runner.merge(found, phases, set(), {"t.py::test_a@group": "t.py::test_a"})
        self.assertEqual(found, {"t.py::test_a": 0.75, "t.py::test_b[x@y]": 1.0})

    def test_a_test_that_did_not_run_stays_untimed(self):
        found = {"t.py::test_a": None, "t.py::test_b": None}
        phases = {"t.py::test_a": {"setup": 0.5}, "t.py::test_b": {"call": 0.5}}
        runner.merge(found, phases, {"t.py::test_b"}, {})
        self.assertEqual(found, {"t.py::test_a": None, "t.py::test_b": None})


if __name__ == "__main__":
    unittest.main()
