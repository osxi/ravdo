"""A wave whose board and records are in a second repository (ADR-0009 points 5 to 7, RV-372).

Real scratch repositories, worktrees, pushes to bare remotes and a real headless launch; the agent
is the fake one of test_headless.py and the board CLI is tests/fixtures/fake-backlog.
"""

import contextlib
import io
import json
import os
import stat
import subprocess
import sys
import unittest
from collections.abc import Callable
from pathlib import Path
from unittest.mock import patch

import support
import test_headless as headless_tests
import test_worker as base
import test_worker_finish as finish_tests
from ravdo import (
    config,
    headless,
    launcher,
    worker,
    worker_common,
    worker_finish,
    worker_launch,
    worker_linked,
    worker_sandbox,
    worker_state,
)

git = finish_tests.git
FAKE_BACKLOG = support.REPO / "tests" / "fixtures" / "fake-backlog"
TOML = (
    '[project]\nname = "demo"\nprefix = "rv"\n'
    '[models]\nallowed = ["sonnet", "gpt-x"]\n'
    '[worker]\nlauncher = "headless"\n'
    '[check]\njobs = ["test"]\n[commands]\nformat = "true"\ntest = "true"\n'
)
TASK = """---
id: RV-8
title: '[CORE-008] Synthetic slice'
status: To Do
labels: []
dependencies: []
milestone: m-1
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 It works
<!-- AC:END -->
"""
TASK_FILE = "backlog/tasks/rv-8 - Synthetic-slice.md"
BRANCH = "feat/rv-8-slice"
AGENT_LINE = "Co-Authored-By: Synthetic Agent <agent@example.invalid>"  # privacy-ok
PRIVATE = ("rv-8", "feat/", "core-008", "synthetic slice")  # never in the code repository's text


def identity(repo: Path) -> None:
    git(repo, "config", "user.name", "t")
    git(repo, "config", "user.email", "t@example.invalid")  # privacy-ok
    # git's background maintenance adds and removes files while read_only() walks the folder.
    git(repo, "config", "maintenance.auto", "false")


def subjects(repo: Path, ref: str = "HEAD") -> list[str]:
    return git(repo, "log", "--first-parent", "--format=%s", ref).splitlines()


def build(at: Path) -> tuple[Path, Path]:
    """(code checkout, workflow checkout), linked, each with a bare remote it is pushed to."""
    code, workflow = at / "code", at / "workflow"
    for repo in (code, workflow):
        repo.mkdir(parents=True)
        git(repo, "init", "-q", "-b", "main")
        identity(repo)
    (code / ".gitignore").write_text("reports/\n*.local.*\n")
    (code / ".ravdo").symlink_to(support.REPO / "framework")
    (code / "a.txt").write_text("base\n")
    (workflow / ".gitignore").write_text("telemetry/\nreports/\n.records.lock\n")
    (workflow / "ravdo.toml").write_text(TOML)
    (workflow / "backlog/tasks").mkdir(parents=True)
    (workflow / "backlog/milestones").mkdir()
    (workflow / "backlog/config.yml").write_text('task_prefix: "rv"\n')
    (workflow / "backlog/milestones/m-1 - one.md").write_text("---\nid: m-1\ntitle: One\n---\n")
    (workflow / TASK_FILE).write_text(TASK)
    for repo in (code, workflow):
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "base")
        remote = at / f"{repo.name}.git"
        git(at, "init", "-q", "--bare", "-b", "main", str(remote))
        git(repo, "remote", "add", "origin", str(remote))
        git(repo, "push", "-q", "-u", "origin", "main")
    git(code, "config", "ravdo.workflow", str(workflow))
    return code, workflow


def add_worker(code: Path, wt: Path) -> None:
    """A finished worker's branch and worktree, as a launch without the sandbox leaves them."""
    git(code, "worktree", "add", "-qb", BRANCH, str(wt))
    worker_commit(wt)


def worker_commit(wt: Path) -> None:
    (wt / "b.txt").write_text("work\n")
    git(wt, "add", "b.txt")
    git(wt, "commit", "-qm", "Add the second file", "-m", AGENT_LINE)
    (wt / "reports").mkdir(exist_ok=True)
    (wt / "reports/rv-8-handoff.md").write_text("# RV-8\n\nHANDOFF COMPLETE\n")


class Base(unittest.TestCase):
    """Two linked repositories and a finished worker; ravdo's own subcommands are recorded."""

    worker = True

    def setUp(self):
        self.tmp = support.mkdtemp()
        env = {"RAVDO_BACKLOG_CLI": f"{sys.executable} {FAKE_BACKLOG}"}
        patcher = patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("AGENT_NAME", None)
        self.new_project("p")

    def new_project(self, name: str) -> None:
        self.code, self.workflow = build(self.tmp / name)
        self.wt = self.tmp / name / "wt"
        if self.worker:
            add_worker(self.code, self.wt)
        self.cli, self.ci = [], ("passed", "u/1")
        self.reload()

    def reload(self, push: bool = True, **tables) -> None:
        self.cfg = config.load(self.code, self.workflow)
        over = {"policy": {"push_after_integrate": push}, **tables}
        self.cfg = self.cfg.having(over)

    def fake_cli(self, cfg, *args):
        self.cli.append(list(args))
        return 0

    def run_worker(self, *args) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with (
            patch.object(worker_common, "run_cli", self.fake_cli),
            patch.object(worker_finish, "read_ci", lambda cfg, sha: self.ci),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            rc = worker.main(self.cfg, list(args))
        return rc, out.getvalue(), err.getvalue()

    def ok(self, *args) -> str:
        rc, out, err = self.run_worker(*args)
        self.assertEqual(rc, 0, out + err)
        return out

    def refused(self, *args) -> str:
        rc, out, err = self.run_worker(*args)
        self.assertEqual(rc, 1, out + err)
        return err

    def remote(self, repo: Path) -> str:
        return git(repo.parent / f"{repo.name}.git", "rev-parse", "main").strip()

    def head(self, repo: Path) -> str:
        return git(repo, "rev-parse", "HEAD").strip()

    def assert_no_private_text(self, repo: Path) -> None:
        text = git(repo, "log", "--format=%B", "main").lower()
        for word in PRIVATE:
            self.assertNotIn(word, text)

    def assert_finished_once(self) -> None:
        """One merge, one close-out, one note, both remotes current, nothing left behind."""
        self.assertEqual(subjects(self.code), ["Merge finished work", "base"])
        self.assertEqual(len(git(self.code, "log", "--merges", "--format=%H").split()), 1)
        self.assert_no_private_text(self.code)
        self.assertIn(AGENT_LINE, git(self.code, "log", "--format=%B"))
        self.assertEqual(subjects(self.workflow), ["Close out RV-8: board and records", "base"])
        note = f"Shipped in code commit {self.head(self.code)}."
        self.assertEqual((self.workflow / TASK_FILE).read_text().count(note), 1)
        for repo in (self.code, self.workflow):
            self.assertEqual(self.remote(repo), self.head(repo), repo.name)
            self.assertEqual(git(repo, "status", "--porcelain"), "", repo.name)
        self.assertFalse(self.wt.exists())
        self.assertEqual(list((self.code / "reports").rglob("*.json")), [])
        self.assertTrue((self.code / "reports/rv-8-handoff.md").is_file())


class FinishTest(Base):
    def test_finish_ships_the_code_and_closes_the_board_in_its_own_repository(self):
        out = self.ok("finish", "RV-8", "--delete-branch")
        self.assert_finished_once()
        self.assertEqual(git(self.code, "branch", "--list", "feat/*"), "")
        self.assertIn(["telemetry", "outcome", "RV-8", "merged", self.head(self.code)], self.cli)
        self.assertIn("CI passed", out)

    def test_a_kept_branch_is_not_pushed(self):
        self.ok("finish", "RV-8")
        self.assertTrue(git(self.code, "branch", "--list", BRANCH).strip())
        self.assertEqual(
            git(self.tmp / "p/code.git", "branch", "--format=%(refname:short)").split(), ["main"]
        )

    def test_the_users_merge_log_setting_adds_no_branch_name(self):
        git(self.code, "config", "merge.log", "true")
        self.ok("finish", "RV-8")
        self.assert_finished_once()

    def test_a_conflict_resolved_by_hand_keeps_the_neutral_message(self):
        (self.code / "b.txt").write_text("other\n")
        git(self.code, "add", "b.txt")
        git(self.code, "commit", "-qm", "Other side")
        self.assertIn("unmerged", self.refused("finish", "RV-8"))
        bench = self.code.parent / ".ravdo-worktrees/code/finish-rv-8"
        (bench / "b.txt").write_text("both\n")
        git(bench, "add", "b.txt")
        git(bench, "commit", "-q", "--no-edit")
        merge = self.head(bench)
        self.ok("finish", "RV-8")
        self.assertEqual(self.head(self.code), merge)
        self.assertEqual(subjects(self.code)[0], "Merge finished work")
        self.assert_no_private_text(self.code)

    def test_a_fix_after_a_failed_check_lands_and_the_note_names_the_merge(self):
        base = self.head(self.code)
        with patch.object(self, "fake_cli", lambda cfg, *args: int(args[0] == "check")):
            self.assertIn("check --full failed", self.refused("finish", "RV-8"))
        self.assertEqual((self.head(self.code), self.remote(self.code)), (base, base))
        self.assertEqual(subjects(self.workflow), ["base"])
        (self.wt / "a.txt").write_text("fixed\n")
        git(self.wt, "commit", "-qam", "Repair the first file")
        self.ok("finish", "RV-8")
        self.assert_finished_once()
        self.assertEqual((self.code / "a.txt").read_text(), "fixed\n")

    def test_a_board_folder_in_the_code_repository_is_code(self):
        """The quick steps are for a board that is here; in this project it is elsewhere."""

        def cli(cfg, *args):
            if args[0] == "check" and self.cli.count(["check", "--full"]) == 0:
                (self.code / "backlog").mkdir()
                (self.code / "backlog/data.txt").write_text("x\n")
                git(self.code, "add", "backlog")
                git(self.code, "commit", "-qm", "Own data")
            self.cli.append(list(args))
            return 0

        with patch.object(self, "fake_cli", cli):
            self.ok("finish", "RV-8")
        self.assertEqual(self.cli.count(["check", "--full"]), 2)
        self.assert_no_private_text(self.code)

    def test_a_task_like_file_of_the_code_is_an_ordinary_conflict(self):
        for repo, text in ((self.code, "one\n"), (self.wt, "two\n")):
            (repo / "backlog/tasks").mkdir(parents=True)
            (repo / "backlog/tasks/own.md").write_text(text)
            git(repo, "add", "backlog")
            git(repo, "commit", "-qm", "Own data")
        self.assertIn("backlog/tasks/own.md", self.refused("finish", "RV-8"))

    def test_without_the_push_policy_nothing_is_pushed(self):
        self.reload(push=False)
        before = [self.remote(repo) for repo in (self.code, self.workflow)]
        out = self.ok("finish", "RV-8")
        self.assertEqual([self.remote(repo) for repo in (self.code, self.workflow)], before)
        self.assertIn("push the code first", out)
        self.assertEqual(len(subjects(self.workflow)), 2)

    def test_a_workflow_without_a_remote_is_committed_and_said(self):
        git(self.workflow, "remote", "remove", "origin")
        out = self.ok("finish", "RV-8")
        self.assertIn("no remote", out)
        self.assertEqual(self.remote(self.code), self.head(self.code))
        self.assertEqual(len(subjects(self.workflow)), 2)

    def test_a_board_that_takes_no_note_is_said_and_does_not_stop_finish(self):
        with patch.dict(os.environ, {"RAVDO_BACKLOG_CLI": "false"}):
            rc, out, err = self.run_worker("finish", "RV-8")
        self.assertEqual(rc, 0, err)
        self.assertIn(f"Shipped in code commit {self.head(self.code)}", err)

    def test_other_edits_in_the_workflow_stay_uncommitted_and_are_named(self):
        (self.workflow / "ravdo.toml").write_text(TOML + "# edit\n")
        out = self.ok("finish", "RV-8")
        self.assertIn("ravdo.toml", out)
        self.assertEqual(git(self.workflow, "status", "--porcelain").split(), ["M", "ravdo.toml"])

    def test_a_failed_ci_run_fails_the_command_after_the_board_is_pushed(self):
        self.ci = ("failed", "u/2")
        self.assertIn("CI run failed", self.refused("finish", "RV-8"))
        self.assertEqual(self.remote(self.workflow), self.head(self.workflow))

    def test_an_unusable_workflow_stops_before_the_merge(self):
        head = self.head(self.code)
        git(self.workflow, "checkout", "-q", "--detach")
        for verb in ("finish", "close", "commit"):
            self.assertIn("detached", self.refused(verb, "RV-8"))
        self.assertEqual(self.head(self.code), head)
        self.assertTrue(self.wt.exists())

    def test_codex_changes_are_committed_without_the_task_id(self):
        rules = self.wt / worker_common.CODEX_PERMISSIONS
        rules.parent.mkdir(parents=True)
        rules.write_text("")
        (self.wt / "c.txt").write_text("x\n")
        self.assertIn("leave the task id", self.refused("finish", "RV-8"))


class CloseTest(Base):
    def test_close_after_a_merge_by_hand_commits_the_board_and_pushes_nothing(self):
        git(self.code, "merge", "-q", "--no-ff", "-m", "Merge finished work", BRANCH)
        out = self.ok("close", "RV-8")
        self.assertFalse(self.wt.exists())
        self.assertEqual(subjects(self.workflow)[0], "Close out RV-8: board and records")
        self.assertIn(self.head(self.code), (self.workflow / TASK_FILE).read_text())
        self.assertNotEqual(self.remote(self.workflow), self.head(self.workflow))
        self.assertIn("push the code first", out)

    def test_commit_records_later_edits_in_the_workflow_only(self):
        self.ok("finish", "RV-8")
        head = self.head(self.code)
        done = (self.workflow / TASK_FILE).read_text().replace("To Do", "Done")
        (self.workflow / TASK_FILE).write_text(done)
        (self.workflow / "docs/records/cir").mkdir(parents=True)
        (self.workflow / "docs/records/cir/0001-slice.md").write_text("synthetic\n")
        self.ok("commit", "RV-8")
        self.assertEqual(subjects(self.workflow)[0], "Record RV-8: board and records")
        self.assertEqual(git(self.workflow, "status", "--porcelain"), "")
        self.assertEqual(self.head(self.code), head)
        (self.code / "a.txt").write_text("left\n")
        self.assertIn("not clean", self.refused("commit", "RV-8"))


class Killed(BaseException):
    """The process ends here: nothing in ravdo may catch it."""


class RerunBase(Base):
    """AC 3: `finish` is stopped before one of its steps, then run again.

    test_worker_two_repositories_stops.py does it for every step that changes something. A git
    command in READS is no step: a stop before it leaves what a stop before a step beside it
    leaves. Only a new lock file and the empty folder for temporary worktrees can differ, and a
    second run takes both as it finds them."""

    READS = {"diff", "ls-files", "merge-base", "rev-list", "rev-parse", "status", "symbolic-ref"}

    worker = False  # each round builds its own project

    def finish(self, before_step: Callable[[str], None] = lambda step: None) -> None:
        def counted(label, real):
            def call(*args, **kw):
                if label != "git_run" or args[1] not in self.READS:
                    before_step(f"{label} {' '.join(str(a) for a in args[1:3])}")
                return real(*args, **kw)

            return call

        seams = [
            (worker_common, "git_run"),
            (worker_finish, "read_ci"),
            (worker_finish, "keep_handoff"),
            (worker_finish, "note_commit"),
            (worker_state, "drop"),
            (worker_linked, "save"),
            (worker_linked, "clear"),
            (launcher.Launcher, "call"),
        ]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.object(worker_finish, "read_ci", lambda cfg, sha: self.ci))
            for owner, name in seams:
                wrapped = counted(name, getattr(owner, name))
                stack.enter_context(patch.object(owner, name, wrapped))
            cli = counted("run_cli", self.fake_cli)
            stack.enter_context(patch.object(worker_common, "run_cli", cli))
            stack.enter_context(contextlib.redirect_stdout(out))
            stack.enter_context(contextlib.redirect_stderr(err))
            rc = worker.main(self.cfg, ["finish", "RV-8", "--delete-branch"])
        self.assertEqual(rc, 0, out.getvalue() + err.getvalue())

    def fresh(self, name: str) -> None:
        self.new_project(name)
        add_worker(self.code, self.wt)

    def assert_the_board_is_never_ahead(self) -> None:
        if len(subjects(self.workflow.parent / "workflow.git", "main")) > 1:
            self.assertEqual(
                subjects(self.code.parent / "code.git", "main")[0], subjects(self.code)[0]
            )
            self.assertEqual(self.remote(self.code), self.head(self.code))

    def run_again(self) -> None:
        self.assert_the_board_is_never_ahead()
        self.finish()
        self.assert_finished_once()
        self.assertEqual(git(self.code, "branch", "--list", "feat/*"), "")

    def stopped_and_run_again(self, **chosen) -> support.Stops:
        self.fresh("stopped")
        stops = support.Stops(self, self.tmp / "stopped", self.run_again, **chosen)
        self.finish(stops)
        self.assert_finished_once()
        return stops

    def steps(self) -> list[str]:
        self.fresh("whole")
        steps = []
        self.finish(steps.append)
        self.assert_finished_once()
        return steps


class RerunTest(RerunBase):
    def test_code_is_pushed_after_the_check_and_before_the_board(self):
        order = []
        marks = ("check --full", "merge -q", "git_run push", "worktree remove", "git_run commit")
        for step in self.steps():
            order += [mark for mark in marks if mark in step]
        # The base branch is fast-forwarded and the temporary worktree goes; then the push.
        checked = ["check --full", "merge -q", "worktree remove"]
        self.assertEqual(
            order,
            [*checked, "git_run push", "worktree remove", "git_run commit", "git_run push"],
        )

    @support.slow
    def test_a_stop_after_the_worktree_is_gone_is_completed(self):
        steps = self.steps()
        gone = max(n for n, step in enumerate(steps) if "worktree remove" in step)
        last_push = max(n for n, step in enumerate(steps) if "git_run push" in step)
        numbers = {gone + 1, last_push}
        stops = self.stopped_and_run_again(chosen=numbers.__contains__)
        self.assertEqual(len(stops.stopped), 2, stops.seen)

    def test_a_push_the_workflow_remote_refuses_is_completed_later(self):
        self.fresh("refused")
        hook = self.workflow.parent / "workflow.git/hooks/pre-receive"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.assertIn("push the workflow failed", self.refused("finish", "RV-8"))
        self.assertEqual(self.remote(self.code), self.head(self.code))
        hook.unlink()
        self.assertIn("already merged", self.ok("finish", "RV-8"))
        self.assert_finished_once()

    def test_a_workspace_that_does_not_close_never_holds_up_the_board(self):
        self.fresh("herdr")
        exe = self.tmp / "byo"
        answers = {
            "capabilities": {
                "protocol": 1,
                "name": "byo",
                "verbs": ["capabilities", "launch", "stop", "close"],
            },
            "stop": {"stopped": True, "resource": "workspace w9"},
        }
        exe.write_text(
            f"#!{sys.executable}\nimport json, sys\nanswers = {answers!r}\n"
            "found = answers.get(sys.argv[1])\n"
            "print(json.dumps(found or {'error': 'no such workspace'}))\nsys.exit(not found)\n"
        )
        exe.chmod(0o755)
        self.reload(worker={"launcher": str(exe)})
        self.assertIn("close workspace w9 failed", self.refused("finish", "RV-8"))
        out = self.ok("finish", "RV-8")
        self.assertIn("close it yourself", out)
        self.assert_finished_once()

    def test_a_closed_workspace_is_not_closed_again(self):
        """Its id may be another worker's by the time finish runs again."""
        self.fresh("once")
        exe, log = self.tmp / "logging", self.tmp / "closed.log"
        verbs = ["capabilities", "launch", "stop", "close"]
        exe.write_text(
            f"#!{sys.executable}\nimport json, sys\n"
            f"answers = {{'capabilities': dict(protocol=1, name='b', verbs={verbs!r}),\n"
            "           'stop': dict(stopped=True, resource='workspace w9'),\n"
            "           'close': dict(closed=True)}\n"
            f"if sys.argv[1] == 'close':\n    open({str(log)!r}, 'a').write('closed\\n')\n"
            "print(json.dumps(answers[sys.argv[1]]))\n"
        )
        exe.chmod(0o755)
        self.reload(worker={"launcher": str(exe)})
        hook = self.workflow.parent / "workflow.git/hooks/pre-receive"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        for _ in range(2):  # by the first run, and not by a second one that stops again
            self.assertIn("push the workflow failed", self.refused("finish", "RV-8"))
        hook.unlink()
        self.ok("finish", "RV-8")
        self.assertEqual(log.read_text(), "closed\n")
        self.assert_finished_once()

    def test_close_does_not_push_a_board_whose_code_was_not_pushed(self):
        self.fresh("close")
        git(self.code, "merge", "-q", "--no-ff", "-m", "Merge finished work", BRANCH)
        with (
            patch.object(worker_finish, "commit_board", side_effect=Killed),
            self.assertRaises(Killed),
        ):
            self.run_worker("close", "RV-8")
        before = self.remote(self.workflow)
        self.assertIn("push the code first", self.ok("finish", "RV-8"))
        self.assertEqual(self.remote(self.workflow), before)
        self.assertEqual(len(subjects(self.workflow)), 2)

    def test_a_new_worker_of_the_task_wins_over_an_old_record(self):
        self.fresh("again")
        with (
            patch.object(worker_finish, "commit_board", side_effect=Killed),
            self.assertRaises(Killed),
        ):
            self.run_worker("finish", "RV-8", "--delete-branch")
        self.wt = self.wt.with_name("second")
        git(self.code, "worktree", "add", "-qb", "feat/rv-8-more", str(self.wt))
        (self.wt / "c.txt").write_text("more\n")
        git(self.wt, "add", "c.txt")
        git(self.wt, "commit", "-qm", "Add the third file")
        self.ok("finish", "RV-8")
        self.assertTrue((self.code / "c.txt").is_file())
        self.assertFalse(self.wt.exists())


class WaveBase(headless_tests.HeadlessBase):
    """A real launch in the two repositories, by the headless launcher."""

    def setUp(self):
        super().setUp()
        self.code, self.workflow = build(self.tmp / "p")
        self.root = self.code  # for the inherited helpers
        self.wt = self.tmp / "p/.ravdo-worktrees/code/feat-rv-8-slice"
        os.environ["RAVDO_BACKLOG_CLI"] = f"{sys.executable} {FAKE_BACKLOG}"
        self.home = self.tmp / "home"
        self.home.mkdir()
        env = {"HOME": str(self.home), "RAVDO_CPU_DIR": str(self.tmp / "cpu")}
        patcher = patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(os.environ.pop, "RAVDO_BACKLOG_CLI", None)
        self.addCleanup(self.forget)
        self.sandbox_ready(None)
        self.reload()

    def reload(self, **over):
        push = {"policy": {"push_after_integrate": True}}
        self.cfg = config.load(self.code, self.workflow).having({**push, **over})

    def forget(self):
        for record in worker_state.records(self.code):
            worker_state.forget(self.code, record)

    def settings(self) -> dict:
        path = worker_state.folder(self.code, BRANCH) / worker_state.SETTINGS
        return json.loads(path.read_text())

    def ravdo(self, *args, cwd=None) -> subprocess.CompletedProcess:
        """A command as the worker runs it in its worktree, or as anyone does in `cwd`."""
        env = {k: v for k, v in os.environ.items() if not k.startswith("RAVDO_")}
        env |= {**support.SHARE_OFF, "RAVDO_BACKLOG_CLI": f"{sys.executable} {FAKE_BACKLOG}"}
        return subprocess.run(
            [str(support.REPO / "framework/ravdo"), *args],
            cwd=cwd or self.wt,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
        )


class WaveTest(WaveBase):
    def test_launch_watch_finish_and_commit_across_both_repositories(self):
        """AC 1, with ravdo's own subcommands run for real in the code checkout."""
        self.assertEqual(self.ravdo("records", "sync", cwd=self.code).returncode, 0)
        git(self.workflow, "add", "-A")
        git(self.workflow, "commit", "-qm", "index")
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertIn(f"claimed RV-8 in {self.workflow} for @rv8", out)
        self.assertEqual(subjects(self.workflow), ["Claim RV-8 for rv8", "index", "base"])
        self.assertEqual(subjects(self.code), ["base"])
        task = (self.workflow / TASK_FILE).read_text()
        self.assertIn("status: In Progress", task)
        self.assertIn("provider claude, model sonnet", task)
        headless_tests.until(lambda: not headless.alive(self.agent()))
        worker_commit(self.wt)
        self.assertEqual(git(self.wt, "rev-parse", "--abbrev-ref", "HEAD").strip(), "HEAD")
        handoff = self.wt / "reports/rv-8-handoff.md"
        with patch.object(worker_launch, "START_DELAY", 0):
            rc, out, err = self.run_worker("watch", "rv8", str(self.wt), str(handoff))
        self.assertEqual((rc, out), (0, "READY: 1 commits\n"), err)
        with patch.object(worker_finish, "read_ci", return_value=("passed", "")):
            rc, out, err = self.run_worker("finish", "RV-8")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(subjects(self.code), ["Merge finished work", "base"])
        text = git(self.code, "log", "--format=%B").lower()
        self.assertFalse([word for word in PRIVATE if word in text])
        self.assertIn(AGENT_LINE.lower(), text)
        self.assertEqual(
            subjects(self.workflow),
            ["Close out RV-8: board and records", "Claim RV-8 for rv8", "index", "base"],
        )
        for repo in (self.code, self.workflow):
            self.assertEqual(git(repo, "status", "--porcelain"), "", repo.name)
            self.assertEqual(
                git(repo, "rev-parse", "HEAD"), git(repo, "rev-parse", "origin/main"), repo.name
            )
        outcomes = (self.workflow / "telemetry/outcomes.jsonl").read_text()
        self.assertIn('"merged"', outcomes)
        self.assertFalse(self.wt.exists())
        self.assertFalse((self.code / ".git/commondir").exists())

    def test_a_claim_needs_the_workflows_own_default_branch(self):
        git(self.code, "branch", "-m", "main", "trunk")
        self.reload(policy={"base_branch": "trunk"})
        self.assertEqual(self.launch()[0], 0)
        self.assertEqual(subjects(self.workflow)[0], "Claim RV-8 for rv8")

    def test_a_claim_that_cannot_be_made_says_where_to_make_it(self):
        git(self.workflow, "checkout", "-qb", "side")
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertIn(f"{self.workflow} is on side, not main", err)
        self.assertIn(f"commit it in {self.workflow}", out)
        self.assertEqual(subjects(self.workflow), ["base"])

    def test_launch_refuses_a_workflow_that_cannot_take_commits(self):
        def refused(*phrases):
            rc, out, err = self.launch()
            self.assertEqual(rc, 1, out)
            for phrase in phrases:
                self.assertIn(phrase, err)
            self.assertEqual(self.started(), [])
            self.assertEqual(git(self.code, "branch", "--list", "feat/*"), "")

        git(self.workflow, "checkout", "-q", "--detach")
        refused("detached")
        git(self.workflow, "checkout", "-q", "main")
        inside = self.code / "inside"
        inside.mkdir()
        (inside / "ravdo.toml").write_text(TOML)
        (inside / "backlog/tasks").mkdir(parents=True)
        (inside / TASK_FILE).write_text(TASK)
        self.workflow = inside
        self.reload()
        refused("in the code repository")
        bare = self.tmp / "bare"
        inside.rename(bare)
        self.workflow = bare
        self.reload()
        refused("not in a git repository")

    def test_the_contract_names_the_workflow_folder_and_the_commit_rule(self):
        for kind in ("claude", "codex"):
            with self.subTest(kind=kind):
                text = worker_launch.render_contract(
                    self.cfg, "RV-8", BRANCH, Path("/h.md"), "T", "ADR-0001", "", kind
                )
                self.assertIn(str(self.workflow), text)
                self.assertIn("Leave the task id and the branch name out", text)
                self.assertIn("attribution lines stay", text)
        alone = worker_launch.render_contract(
            config.load(self.workflow), "RV-8", BRANCH, Path("/h.md"), "T", "", "", "claude"
        )
        self.assertNotIn("another repository", alone)


class ReadOnlyTest(WaveBase):
    """AC 2: what the sandbox is told, and that ravdo works where the workflow cannot be written."""

    def test_the_workflow_is_readable_and_held(self):
        self.assertEqual(self.launch()[0], 0)
        got, flow = self.settings(), str(self.workflow)
        files = got["sandbox"]["filesystem"]
        self.assertIn(flow, files["denyWrite"])
        self.assertIn(flow, files["allowRead"])
        self.assertNotIn(flow, files["allowWrite"])
        for rule in (f"Edit(/{flow})", f"Edit(/{flow}/**)"):
            self.assertIn(rule, got["permissions"]["deny"])
        self.assertFalse([r for r in got["permissions"]["deny"] if r.startswith(f"Read(/{flow}")])
        self.assertEqual(got["env"]["RAVDO_WORKFLOW"], flow)

    def test_no_setting_opens_it(self):
        for path in (self.workflow, self.workflow / "backlog", self.workflow.parent):
            self.reload(worker={"launcher": "headless", "sandbox_write": [str(path)]})
            with self.subTest(path=path), self.assertRaises(worker_state.Refused):
                worker_sandbox.extra_writes(self.cfg)

    def test_a_workflow_folder_that_cannot_be_held_alone_is_refused_before_the_worktree(self):
        def refused(why):
            rc, out, err = self.launch()
            self.assertEqual(rc, 1, out)
            self.assertIn(why, err)
            self.assertEqual(git(self.code, "branch", "--list", "feat/*"), "")

        odd = self.workflow.with_name("work (1)")
        self.workflow.rename(odd)
        self.workflow = odd
        self.reload()
        refused("pattern")
        above = self.code.parent  # it holds the code checkout and its worktrees
        for item in [*odd.iterdir()]:
            item.rename(above / item.name)
        self.workflow = above
        self.reload()
        refused("holds")

    def read_only(self) -> None:
        """What a denied path is to a sandboxed command, by permissions: bubblewrap cannot nest."""
        paths = [self.workflow, *self.workflow.rglob("*")]
        modes = {p: stat.S_IMODE(p.stat().st_mode) for p in paths}
        for path, mode in modes.items():
            path.chmod(mode & ~0o222)
        self.addCleanup(lambda: [p.chmod(m) for p, m in modes.items()])

    @support.slow
    @unittest.skipIf(os.geteuid() == 0, "root writes read-only files")
    def test_a_worker_reads_the_board_and_records_and_its_check_passes(self):
        made = self.ravdo("records", "new", "adr", "Synthetic choice", cwd=self.code)
        self.assertEqual(made.returncode, 0, made.stderr)
        git(self.workflow, "add", "-A")
        git(self.workflow, "commit", "-qm", "record")
        self.assertEqual(self.launch()[0], 0)
        self.read_only()
        for args, phrase in (
            (["tasks"], "Synthetic slice"),
            (["ready"], "Synthetic choice"),
            (["check"], "All checks passed."),
        ):
            with self.subTest(args=args):
                done = self.ravdo(*args)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn(phrase, done.stdout)
        for args in (
            ["records", "new", "adr", "Refused choice"],
            ["backlog", "task", "edit", "RV-8", "-s", "Done"],
        ):
            with self.subTest(args=args):
                self.assertNotEqual(self.ravdo(*args).returncode, 0)
        self.assertEqual(git(self.workflow, "status", "--porcelain"), "")

    @unittest.skipIf(os.geteuid() == 0, "root writes read-only files")
    def test_the_sqlite_board_is_readable_too(self):
        with (self.workflow / "ravdo.toml").open("a") as fh:
            fh.write('[board]\nbackend = "sqlite"\n')
        made = self.ravdo_in_code("create", "[CORE-009] Stored slice")
        self.assertEqual(made.returncode, 0, made.stderr)
        git(self.code, "worktree", "add", "-qb", BRANCH, str(self.wt))
        self.read_only()
        done = self.ravdo("tasks")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Stored slice", done.stdout)

    def ravdo_in_code(self, verb: str, title: str) -> subprocess.CompletedProcess:
        """A board write as the coordinator makes it, through the bundled executable."""
        env = {
            **os.environ,
            "RAVDO_ROOT": str(self.workflow),
            "RAVDO_CODE_ROOT": str(self.code),
            "RAVDO_CONFIG": str(self.tmp / "config.json"),
            "RAVDO_PROTOCOL": "1",
        }
        cfg = config.load(self.code, self.workflow)
        (self.tmp / "config.json").write_text(config.to_json(cfg))
        exe = support.REPO / "framework/plugins/ravdo-board-sqlite"
        payload = {"title": title, "milestone": "m-1", "criteria": ["It works"]}
        return subprocess.run(
            [str(exe), verb],
            cwd=self.workflow,
            env=env,
            input=json.dumps(payload),
            capture_output=True,
            text=True,
        )


class UnlinkedTest(finish_tests.FinishBase):
    """AC 5: one repository gets the messages and the one push it got before."""

    def test_messages_and_pushes_are_unchanged(self):
        real = self.fake_cli

        def cli(cfg, *args):
            if args[0] == "format":
                (self.root / "backlog").mkdir()
                (self.root / "backlog/note.md").write_text("n\n")
            return real(cfg, *args)

        self.fake_cli = cli
        rc, out, err = self.finish("RV-33", push=True)
        self.assertEqual(rc, 0, err)
        self.assertEqual(
            subjects(self.root),
            ["Close out RV-33: board and records", "Merge branch 'feat/rv-33-slug'", "base"],
        )
        self.assertEqual(self.pushed, [("push",)])
        self.assertNotIn("workflow", out)
        self.assertNotIn(["telemetry", "outcome", "RV-33", "merged"], [c[:4] for c in self.cli])
        self.assertEqual(list((self.root / "reports").rglob("*.json")), [])


class UnlinkedClaimTest(base.WorkerTestBase):
    launch = base.LaunchTest.launch
    seed_task_file = base.LaunchTest.seed_task_file
    head_files = base.LaunchTest.head_files

    def test_the_claim_message_is_unchanged(self):
        self.seed_task_file()
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.head_files()[0], "Claim RV-8 for rv8")
        self.assertIn("claimed RV-8 on main for @rv8", out)


if __name__ == "__main__":
    unittest.main()
