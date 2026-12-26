"""`[policy] shared_main`: off by default, and refused where clones cannot share main (ADR-0012)."""

import contextlib
import io
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import config, doctor_checks, shared_main, worker

TOML = """[project]
name = "x"
prefix = "RV"
[board]
backend = "{board}"
[policy]
push_after_integrate = {push}
{key}
"""


def toml(key: str = "shared_main = true", board: str = "backlog-md", push: str = "true") -> str:
    return TOML.format(key=key, board=board, push=push)


class SharedMainTest(unittest.TestCase):
    def clone(self, **settings):
        _remote, a, _b = support.two_clones(support.mkdtemp(), {"ravdo.toml": toml(**settings)})
        return a

    def problem(self, **settings):
        return shared_main.problem(config.load(self.clone(**settings)))

    def test_it_is_off_by_default_and_then_nothing_is_looked_at(self):
        cfg = config.load(self.clone(key="", board="sqlite", push="false"))
        self.assertIs(cfg.get("policy", "shared_main"), False)
        with patch.object(shared_main, "git", side_effect=AssertionError("git was called")):
            self.assertIsNone(shared_main.problem(cfg))

    def test_a_clone_with_an_upstream_that_may_push_is_accepted(self):
        self.assertIsNone(self.problem())
        self.assertIsNone(self.problem(board="flat-files"))

    def test_each_refusal_says_why_in_one_line(self):
        for why, settings in {
            "sqlite": {"board": "sqlite"},
            "push_after_integrate": {"push": "false"},
            "true or false": {"key": 'shared_main = "yes"'},
        }.items():
            found = self.problem(**settings)
            self.assertIn(why, found or "", settings)
            self.assertIn("shared_main", found)
            self.assertNotIn("\n", found)

    def test_a_branch_without_an_upstream_is_refused(self):
        root = self.clone()
        support.git(root, "branch", "--unset-upstream", "main")
        self.assertIn("upstream", shared_main.problem(config.load(root)) or "")

    def test_a_separate_workflow_repository_needs_an_upstream_too(self):
        code = self.clone()
        workflow = self.clone()
        self.assertIsNone(shared_main.problem(config.load(code, workflow)))
        support.git(workflow, "branch", "--unset-upstream", "main")
        self.assertIn(str(workflow), shared_main.problem(config.load(code, workflow)) or "")

    def test_launch_resume_finish_and_commit_refuse_before_anything_else(self):
        cfg = config.load(self.clone(board="sqlite"))
        before = support.git(cfg.root, "status", "--porcelain")
        for args in (
            ["launch", "1", "slug", "claude", "opus", "medium", "", ""],
            ["resume", "1", "claude", "opus", "medium", "", ""],
            ["finish", "RV-1"],
            ["commit", "RV-1"],
        ):
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(worker.main(cfg, args), 1, args)
            self.assertIn("shared_main", errors.getvalue(), args)
        self.assertEqual(support.git(cfg.root, "status", "--porcelain"), before)

    def test_doctor_reports_it_only_when_it_is_on(self):
        for settings, want in (
            ({"key": ""}, []),
            ({}, [True]),
            ({"push": "false"}, [False]),
        ):
            seen = []
            cfg = config.load(self.clone(**settings))
            doctor_checks.shared_main_lines(cfg, lambda ok, *_a, _to=seen, **_kw: _to.append(ok))
            self.assertEqual(seen, want, settings)


class TwoClonesTest(unittest.TestCase):
    def test_both_clones_track_one_main(self):
        remote, a, b = support.two_clones(support.mkdtemp(), {"f.txt": "x\n"})
        tips = {support.git(repo, "rev-parse", "main") for repo in (remote, a, b)}
        self.assertEqual(len(tips), 1)
        for clone in (a, b):
            self.assertEqual(support.git(clone, "rev-parse", "--abbrev-ref", "@{u}"), "origin/main")
            self.assertEqual(support.git(clone, "status", "--porcelain"), "")

    @support.slow
    def test_a_clone_beside_this_one_may_remove_the_folder_they_share_meanwhile(self):
        _remote, a, _b = support.two_clones(support.mkdtemp(), {"f.txt": "x\n"})
        aside = shared_main.Aside(a, "main", "finish-x")
        real, removed = os.mkdir, []

        def mkdir(path, *args, **options):
            real(path, *args, **options)
            if Path(path).name == ".ravdo-worktrees" and not removed:
                os.rmdir(path)
                removed.append(path)

        with patch.object(os, "mkdir", mkdir), contextlib.redirect_stdout(io.StringIO()):
            aside.add_worktree("main")
        self.assertEqual(len(removed), 1)
        self.assertTrue((aside.top / "f.txt").is_file())
        aside.close()
        self.assertFalse(aside.top.parent.parent.exists())


if __name__ == "__main__":
    unittest.main()
