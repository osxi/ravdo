"""Project command profile (ADR-0007): the reusable suite and the check/override boundary."""

import contextlib
import io
import os
import tempfile
import unittest
from unittest.mock import patch

import support  # noqa: F401
from ravdo import check, command_conformance, config
from test_check import project, run


class SuiteTest(unittest.TestCase):
    def test_the_bundled_shell_path_passes_for_test_and_format(self):
        results = command_conformance.run()
        self.assertEqual([r for r in results if not r[1]], [])
        names = " ".join(n for n, _, _ in results)
        for word in ("test", "format", "arguments", "project root", "exit status"):
            self.assertIn(word, names)
        for word in ("full", "--jobs", "public override", "check"):
            self.assertIn(word, names)

    def test_a_run_leaves_nothing_in_the_temp_directory(self):
        base = support.mkdtemp()
        with patch.object(tempfile, "tempdir", str(base)):
            self.assertEqual([r for r in command_conformance.run() if not r[1]], [])
            with contextlib.redirect_stdout(io.StringIO()):
                command_conformance.main(None, ["conformance"])
        self.assertEqual(sorted(p.name for p in base.iterdir()), [])

    def test_a_failing_check_still_cleans_up(self):
        base = support.mkdtemp()
        with patch.object(tempfile, "tempdir", str(base)):
            with patch.object(check, "passthrough", lambda *a, **k: 0):
                self.assertTrue([r for r in command_conformance.run() if not r[1]])
        self.assertEqual(sorted(p.name for p in base.iterdir()), [])

    def test_a_command_path_that_drops_extra_arguments_fails(self):
        with patch.object(check, "passthrough", lambda cfg, name, extra, *a, **k: 0):
            failed = {n for n, ok, _ in command_conformance.run() if not ok}
        self.assertTrue(any("arguments" in n for n in failed), failed)

    def test_the_command_reports_and_exits_nonzero_on_failure(self):
        cfg = config.Config(support.mkdtemp().resolve(), config.DEFAULTS)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(command_conformance.main(cfg, ["conformance"]), 0)
        self.assertRegex(out.getvalue(), r"command conformance: (\d+) of \1 passed")
        with patch.object(check, "passthrough", lambda *a, **k: 0):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(command_conformance.main(cfg, ["conformance"]), 1)


class CheckBoundaryTest(unittest.TestCase):
    """`check` jobs call [commands] strings directly; public overrides do not reach them."""

    def test_a_public_override_does_not_replace_the_check_job(self):
        cfg = project(
            '[commands]\nlint = "true"\ntest = "echo shell > ran"\n'
            '[commands.override]\ntest = "tools/test"\n'
        )
        (cfg.root / "tools").mkdir()
        (cfg.root / "tools/test").write_text("#!/bin/sh\necho override > ran\n")
        (cfg.root / "tools/test").chmod(0o755)
        self.assertEqual(run(cfg)[0], 0)
        self.assertEqual((cfg.root / "ran").read_text().strip(), "shell")

    @patch.dict(os.environ)
    def test_check_jobs_cap_reaches_the_job_as_ravdo_jobs(self):
        os.environ.pop("RAVDO_JOBS", None)
        cfg = project('[commands]\nlint = "true"\ntest = "echo [$RAVDO_JOBS] > jobs.out"\n')
        self.assertEqual(run(cfg, jobs=2)[0], 0)
        self.assertEqual((cfg.root / "jobs.out").read_text().strip(), "[2]")
        self.assertEqual(run(cfg)[0], 0)
        self.assertEqual((cfg.root / "jobs.out").read_text().strip(), "[]")


if __name__ == "__main__":
    unittest.main()
