"""Opt-in test costs reconcile with module totals without changing ordinary runs."""

import contextlib
import io
import json
import os
import unittest
from unittest.mock import patch

import run
import support


class CostsTest(unittest.TestCase):
    def setUp(self):
        self.directory = support.mkdtemp()
        (self.directory / "test_sample.py").write_text(
            "import subprocess, sys, unittest\n"
            "class Sample(unittest.TestCase):\n"
            "    def test_child(self):\n"
            "        subprocess.run([sys.executable, '-c', 'sum(range(100000))'], check=True)\n"
            "    def test_failure(self):\n"
            "        self.fail('synthetic failure')\n"
            "    @unittest.skip('synthetic skip')\n"
            "    def test_skip(self):\n"
            "        pass\n"
        )

    def execute(self, *args, jobs=1):
        output = io.StringIO()
        with patch.dict(os.environ, {"RAVDO_JOBS": str(jobs)}):
            with contextlib.redirect_stdout(output):
                code = run.main([*args, "test_sample"], self.directory)
        rows = [
            json.loads(line) for line in output.getvalue().splitlines() if line.startswith('{"')
        ]
        return code, rows, output.getvalue()

    def test_report_includes_failed_skipped_child_and_outside_costs(self):
        code, rows, output = self.execute("--costs")
        self.assertEqual(code, 1, output)
        tests = {row["test"].rsplit(".", 1)[-1]: row for row in rows if "test" in row}
        self.assertEqual(set(tests), {"test_child", "test_failure", "test_skip"})
        self.assertIsNone(tests["test_skip"]["secs"])
        self.assertGreater(tests["test_child"]["children_cpu"], 0)
        measured = [row for row in rows[:-1] if row.get("cpu") is not None]
        self.assertEqual(
            [row["cpu"] for row in measured], sorted([row["cpu"] for row in measured], reverse=True)
        )
        module = next(row for row in rows if "module" in row)
        self.assertEqual(module["phase"], "outside tests")
        if run.process_count() is not None:
            self.assertGreaterEqual(module["module_processes"], 1)
            self.assertGreaterEqual(tests["test_child"]["processes"], 1)
        else:
            self.assertEqual(module["module_processes"], "not available")
        total = rows[-1]
        self.assertAlmostEqual(sum(row["cpu"] for row in measured), total["cpu"], places=6)
        self.assertGreaterEqual(total["processes"], module["module_processes"])
        for row in tests.values():
            self.assertAlmostEqual(row["cpu"], row["own_cpu"] + row["children_cpu"])

    def test_fixtures_are_accounted_outside_tests_and_subtests_remain_one_test(self):
        (self.directory / "test_sample.py").write_text(
            "import time, unittest\n"
            "def setUpModule():\n"
            "    time.sleep(0.02)\n"
            "class Sample(unittest.TestCase):\n"
            "    def test_subtests(self):\n"
            "        with self.subTest(skipped=True):\n"
            "            self.skipTest('synthetic subtest skip')\n"
            "        with self.subTest(failed=True):\n"
            "            self.fail('synthetic subtest failure')\n"
        )
        code, rows, output = self.execute("--costs")
        self.assertEqual(code, 1, output)
        tests = [row for row in rows if "test" in row]
        self.assertEqual(len(tests), 1)
        self.assertIsNotNone(tests[0]["secs"])
        self.assertGreaterEqual(next(row for row in rows if "module" in row)["secs"], 0.02)

    def test_fixture_failure_still_reports_module_costs(self):
        (self.directory / "test_sample.py").write_text(
            "import unittest\n"
            "def setUpModule():\n"
            "    raise RuntimeError('synthetic fixture failure')\n"
            "class Sample(unittest.TestCase):\n"
            "    def test_unreached(self):\n"
            "        pass\n"
        )
        code, rows, output = self.execute("--costs")
        self.assertEqual(code, 1, output)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["module"], "test_sample")
        self.assertAlmostEqual(rows[0]["cpu"], rows[1]["cpu"])

    def test_a_fixture_that_skips_every_test_still_reports_module_costs(self):
        (self.directory / "test_sample.py").write_text(
            "import unittest\n"
            "class Sample(unittest.TestCase):\n"
            "    @classmethod\n"
            "    def setUpClass(cls):\n"
            "        raise unittest.SkipTest('synthetic fixture skip')\n"
            "    def test_unreached(self):\n"
            "        pass\n"
        )
        code, rows, output = self.execute("--costs")
        self.assertEqual(code, 0, output)
        self.assertEqual([row.get("module") for row in rows], ["test_sample", None])

    def test_default_output_has_no_cost_rows(self):
        _, rows, _ = self.execute()
        self.assertEqual(rows, [])

    def test_parallel_report_omits_attribution_of_processes(self):
        _, rows, _ = self.execute("--costs", jobs=2)
        self.assertTrue(rows)
        for row in rows[:-1]:
            self.assertNotIn("processes", row)
            self.assertNotIn("module_processes", row)

    def test_unavailable_counter_does_not_fail_the_report(self):
        module = self.directory / "test_sample.py"
        module.write_text(
            "import sys\nsys.modules['__main__'].process_count = lambda: None\n"
            + module.read_text()
        )
        with patch.object(run, "process_count", return_value=None):
            _, rows, _ = self.execute("--costs")
        self.assertEqual(rows[-1]["processes"], "not available")
        self.assertEqual(
            next(row for row in rows if "module" in row)["module_processes"], "not available"
        )
        for row in rows:
            if "test" in row:
                self.assertEqual(row["processes"], "not available")

    def test_counter_reads_only_the_processes_line_and_tolerates_missing_stat(self):
        stat = self.directory / "stat"
        stat.write_text("cpu 1 2 3\nprocesses 1234\nprocs_running 2\n")
        self.assertEqual(run.process_count(stat), 1234)
        stat.write_text("cpu 1 2 3\n")
        self.assertIsNone(run.process_count(stat))
        self.assertIsNone(run.process_count(self.directory / "absent"))
        with patch.object(run.Path, "read_text", side_effect=PermissionError):
            self.assertIsNone(run.process_count(stat))

    def test_every_module_has_a_duration(self):
        times = json.loads((run.HERE / run.TIMES).read_text())
        self.assertEqual(
            sorted(p.stem for p in run.HERE.glob("test_*.py") if p.stem not in times), []
        )
