"""PRE-054: `godot-tool test --shards` splits the suites into RAVDO_JOBS parallel Godot runs."""

import json
import os
import shutil
import subprocess
import sys
import unittest

import support

# Stands in for Godot with GdUnit4: logs its call and writes the JUnit report for the files named
# by -a. A "# fake:<word>" line in a file makes the run that holds it misbehave.
FAKE_GODOT = """
import json, os, signal, sys

args = sys.argv[1:]
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps({"args": args, "data": os.environ.get("XDG_DATA_HOME")}) + "\\n")
if "--import" in args or "-rd" not in args:
    sys.exit(0)
suites, words, names = [], set(), []
for flag, value in zip(args, args[1:]):
    if flag != "-a":
        continue
    names.append(value)
    text = open(value.removeprefix("res://")).read()
    marks = {line.split(":", 1)[1] for line in text.splitlines() if line.startswith("# fake:")}
    words |= marks
    cases = sum(line.startswith("func test_") for line in text.splitlines())
    if "inherited" in marks:
        cases = 1
    if cases and "dropped" not in marks:
        stem = os.path.basename(value).removesuffix(".gd")
        suites.append(f'<testsuite name="{stem}">' + "<testcase/>" * cases + "</testsuite>")
print("ran " + " ".join(names))
sys.stdout.flush()
if "signal" in words:
    os.kill(os.getpid(), signal.SIGKILL)
if "crash" in words:
    sys.exit(134)
if "noreport" not in words:
    report = args[args.index("-rd") + 1].removeprefix("res://") + "/report_1"
    os.makedirs(report)
    with open(report + "/results.xml", "w") as out:
        body = "" if "nocases" in words else "".join(suites)
        out.write("<testsuites>" + body + "</testsuites>")
sys.exit(100 if "fail" in words else 101 if "warn" in words else 0)
"""

SUITE = "extends GdUnitTestSuite\nfunc test_one():\n\tpass\n"


class GodotShardsTest(unittest.TestCase):
    def setUp(self):
        self.base = support.mkdtemp()
        self.project = self.base / "game"
        shutil.copytree(
            support.REPO / "framework/presets/godot", self.project / ".ravdo/presets/godot"
        )
        self.write("addons/gdUnit4/bin/GdUnitCmdTool.gd", "extends SceneTree\n")
        self.files = ["test/a_test.gd", "test/b_test.gd", "test/deep/c d_test.gd"]
        for name in self.files:
            self.write(name, SUITE)
        self.log = self.base / "calls.log"
        fake = self.base / "godot"
        fake.write_text(f"#!{sys.executable}\n{FAKE_GODOT}")
        fake.chmod(0o700)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("RAVDO_", "GODOT"))}
        self.env.update(GODOT=str(fake), FAKE_LOG=str(self.log), RAVDO_JOBS="2")

    def write(self, name, text):
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def run_tool(self, *args, **env):
        self.log.unlink(missing_ok=True)
        return subprocess.run(
            ["sh", ".ravdo/presets/godot/godot-tool", "test", *args],
            cwd=self.project,
            env={**self.env, **env},
            capture_output=True,
            text=True,
            timeout=60,
        )

    def calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def runs(self):
        return [c for c in self.calls() if "--import" not in c["args"]]

    def added(self, call):
        args = call["args"]
        return [args[i + 1] for i, flag in enumerate(args) if flag == "-a"]

    def assert_single_run(self, done, *extra):
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        (run,) = self.runs()
        self.assertEqual(self.added(run)[0], self.env.get("GODOT_TEST_DIR", "res://test"))
        self.assertNotIn("-rd", run["args"])
        for arg in extra:
            self.assertIn(arg, run["args"])

    def test_every_file_runs_exactly_once_after_one_import(self):
        self.write("test/inherited_test.gd", 'extends "base.gd"\n# fake:inherited\n')
        self.write("test/base.gd", "extends GdUnitTestSuite\n")
        self.write("test/.hidden/x_test.gd", SUITE)
        done = self.run_tool("--shards")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        runs = self.runs()
        self.assertEqual(len(runs), 2)
        self.assertEqual(len(self.calls()), 3)
        self.assertIn("--import", self.calls()[0]["args"])
        ran = sorted(name for run in runs for name in self.added(run))
        expected = [*self.files, "test/inherited_test.gd", "test/base.gd"]
        self.assertEqual(ran, sorted(f"res://{name}" for name in expected))
        for key in ("data", "report"):
            values = [r["data"] if key == "data" else r["args"][-1] for r in runs]
            self.assertEqual(len(set(values)), 2, values)
        self.assertIn("2 shards ran 4 test cases", done.stdout)
        self.assertEqual(done.stdout.count("ran res://"), 2)

    def test_no_more_shards_than_files_with_tests(self):
        self.write("test/helper.gd", "extends RefCounted\n")
        done = self.run_tool("--shards", RAVDO_JOBS="8")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(len(self.runs()), 3)

    def test_without_the_flag_ravdo_jobs_changes_nothing(self):
        self.assert_single_run(self.run_tool(RAVDO_JOBS="4"))

    def test_one_job_or_a_bad_value_runs_once(self):
        for jobs in ("1", "0", "many"):
            self.assert_single_run(self.run_tool("--shards", RAVDO_JOBS=jobs))

    def test_other_arguments_run_once_and_say_why(self):
        done = self.run_tool("--shards", "-a", "res://test/a_test.gd")
        self.assert_single_run(done, "res://test/a_test.gd")
        self.assertIn("not split", done.stderr)

    def test_continue_is_passed_to_every_shard(self):
        done = self.run_tool("--shards", "--continue")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue(all("--continue" in run["args"] for run in self.runs()))
        self.assertEqual(len(self.runs()), 2)

    def test_csharp_suites_run_once(self):
        self.write("test/Other.cs", "class Other {}\n")
        done = self.run_tool("--shards")
        self.assert_single_run(done)
        self.assertIn("not split", done.stderr)

    def test_fewer_than_two_files_with_tests_run_once(self):
        self.write("few/a_test.gd", SUITE)
        self.env["GODOT_TEST_DIR"] = "res://few"
        self.assert_single_run(self.run_tool("--shards"))

    def test_a_test_dir_outside_res_runs_once(self):
        self.env["GODOT_TEST_DIR"] = "test"
        self.assert_single_run(self.run_tool("--shards"))

    def broken(self, word):
        self.write("test/b_test.gd", SUITE + f"# fake:{word}\n")
        done = self.run_tool("--shards", RAVDO_JOBS="3")
        self.assertEqual(len(self.runs()), 3, done.stdout + done.stderr)
        self.assertEqual(done.stdout.count("ran res://"), 3, done.stdout)
        return done

    def test_failing_tests_in_one_shard_fail_the_run(self):
        self.assertEqual(self.broken("fail").returncode, 100)

    def test_a_crashed_shard_fails_the_run(self):
        self.assertEqual(self.broken("crash").returncode, 134)

    def test_a_killed_shard_fails_the_run(self):
        self.assertEqual(self.broken("signal").returncode, 137)

    def test_a_shard_without_a_report_fails_the_run(self):
        done = self.broken("noreport")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("no test report", done.stderr)

    def test_a_shard_with_no_test_cases_fails_the_run(self):
        done = self.broken("nocases")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("ran no tests", done.stderr)

    def test_a_file_missing_from_the_report_fails_the_run(self):
        self.write("test/d_test.gd", SUITE)
        self.write("test/b_test.gd", SUITE + "# fake:dropped\n")
        done = self.run_tool("--shards")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("reported no suite for res://test/b_test.gd", done.stderr)

    def test_an_inherited_suite_does_not_stand_in_for_a_missing_file(self):
        self.write("test/a_test.gd", SUITE + "# fake:dropped\n")
        self.write("test/inherited_test.gd", 'extends "base.gd"\n# fake:inherited\n')
        done = self.run_tool("--shards")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("reported no suite for res://test/a_test.gd", done.stderr)

    def test_files_without_tests_that_report_none_are_named(self):
        self.write("test/helper.gd", "extends RefCounted\n")
        done = self.run_tool("--shards")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("no tests reported for res://test/helper.gd", done.stderr)

    def test_a_report_from_an_earlier_run_does_not_count(self):
        self.assertEqual(self.run_tool("--shards").returncode, 0)
        for name in self.files:
            self.write(name, SUITE + "# fake:noreport\n")
        self.assertEqual(self.run_tool("--shards").returncode, 1)

    def test_warnings_exit_101_passes_and_says_so(self):
        done = self.broken("warn")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("exit 101", done.stderr)


if __name__ == "__main__":
    unittest.main()
