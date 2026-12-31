"""`ravdo worker finish`: the coordinator's mechanical integration steps, in order.

A real temp repository with a real linked worktree, a fake `herdr` on PATH, and a recording
stand-in for the `.ravdo/ravdo` subcommands (format, check, telemetry).
"""

import contextlib
import io
import json
import os
import stat
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import (
    check,
    config,
    launcher_herdr,
    record_links,
    telemetry,
    worker,
    worker_common,
    worker_finish,
)
from ravdo.telemetry import report, store

FAKE_HERDR = r"""#!/usr/bin/env python3
import json, os, sys
state = os.environ["FAKE_DIR"]
argv = sys.argv[1:]
with open(os.path.join(state, "calls.jsonl"), "a") as fh:
    fh.write(json.dumps(argv) + "\n")
new = os.environ.get("FAKE_HERDR_095")  # 0.9.5: no `agent exit`, no workspace paths
gone = os.path.join(state, "exited")
if argv[:2] == ["workspace", "list"] and new:
    print(json.dumps({"result": {"workspaces": [
        {"workspace_id": "w1", "focused": True}, {"workspace_id": "w9", "focused": False},
    ]}}))
elif argv[:2] == ["workspace", "list"]:
    print(json.dumps({"result": {"workspaces": [
        {"workspace_id": "w1", "focused": True, "worktree": {"path": "/elsewhere"}},
        {"workspace_id": "w9", "focused": False, "worktree": {"path": os.environ["FAKE_WT"]}},
    ]}}))
elif argv[:2] == ["worktree", "list"]:
    print(json.dumps({"result": {"worktrees": [
        {"path": "/elsewhere", "open_workspace_id": "w1"},
        {"path": os.environ["FAKE_WT"], "open_workspace_id": "w9"},
    ]}}))
elif argv[:2] == ["agent", "exit"] and new:
    print("herdr agent commands:\n  herdr agent list", file=sys.stderr)
    sys.exit(2)
elif argv[:2] == ["agent", "prompt"] and argv[3:] == ["/exit"]:
    if not os.environ.get("FAKE_EXIT_DIALOG"):
        open(gone, "w").close()
    print('{"result": {}}')
elif argv[:2] == ["agent", "read"]:
    print(os.environ.get("FAKE_EXIT_DIALOG") or "idle prompt")
elif argv[:2] == ["agent", "send-keys"]:
    if os.environ.get("FAKE_EXIT_DIALOG") and argv[3:] == ["enter"]:
        open(gone, "w").close()
    print('{"result": {}}')
elif argv[:2] == ["agent", "get"] and os.path.exists(gone):
    print('{"error": {"code": "agent_not_found"}}')
    sys.exit(1)
elif argv[:2] == ["workspace", "close"] and argv[3:4] != ["--group"]:
    print('{"error": {"code": "workspace_group_close_required"}}')
    sys.exit(1)
elif argv[:2] == ["agent", "exit"] and os.environ.get("FAKE_EXIT_FAILS"):
    print("exit failed", file=sys.stderr)
    sys.exit(1)
else:
    print('{"result": {}}')
"""

# A fake `gh`: logs its argv; prints the next canned `run list` answer from state/gh.json
# (a list of JSON values, one per call, the last repeating); exits 1 (not logged in) without it.
FAKE_GH = r"""#!/usr/bin/env python3
import json, os, sys
state = os.environ["FAKE_DIR"]
with open(os.path.join(state, "gh_calls.jsonl"), "a") as fh:
    fh.write(json.dumps(sys.argv[1:]) + "\n")
path = os.path.join(state, "gh.json")
if not os.path.exists(path):
    print("To get started with GitHub CLI, please run: gh auth login", file=sys.stderr)
    sys.exit(1)
answers = json.load(open(path))
print(json.dumps(answers.pop(0) if len(answers) > 1 else answers[0]))
json.dump(answers, open(path, "w"))
"""

BACKGROUND_DIALOG = (
    "  Background work is running\n"
    "  The following will stop when you exit:\n\n"
    "  monitor · synthetic watch\n\n"
    "  ❯ 1. Exit and stop tasks\n"
    "    2. Move to background and exit\n"
    "    3. Stay\n\n"
    "  Enter to confirm · Esc to cancel"
)

NO_FORMAT = '[project]\nname = "demo"\nprefix = "rv"\n[commands]\nformat = ""\n'
TOML = NO_FORMAT.replace('format = ""', 'format = "true"')

# A synthetic adapter that answers only `capabilities`, with CAPS spliced in.
FAKE_ADAPTER = """#!/usr/bin/env python3
import json, sys
if sys.argv[1:] == ["capabilities"]:
    print(json.dumps({"protocol": 1, "name": "fake", "verbs": ["capabilities"], **CAPS}))
else:
    print(json.dumps({"error": "unsupported"}))
    sys.exit(1)
"""


def git(cwd, *args):
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True
    ).stdout


def build(at: Path) -> None:
    """`repo` with one commit, and `wt`, the worktree of a finished worker."""
    root, wt = at / "repo", at / "wt"
    root.mkdir(parents=True)
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "t")
    git(root, "config", "user.email", "t@example.invalid")  # privacy-ok
    (root / "ravdo.toml").write_text(TOML)
    (root / "a.txt").write_text("base\n")
    (root / ".gitignore").write_text("reports/\n")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "base")
    git(root, "worktree", "add", "-qb", "feat/rv-33-slug", str(wt))
    (wt / "b.txt").write_text("work\n")
    git(wt, "add", "-A")
    git(wt, "commit", "-qm", "worker change")


class FinishBase(unittest.TestCase):
    def setUp(self):
        self.tmp = support.mkdtemp()
        bin_dir, self.state = self.tmp / "bin", self.tmp / "state"
        bin_dir.mkdir()
        self.state.mkdir()
        herdr = bin_dir / "herdr"
        herdr.write_text(FAKE_HERDR)
        herdr.chmod(herdr.stat().st_mode | stat.S_IXUSR)
        support.fake_herdr(self, FAKE_HERDR)
        self.root, self.wt = self.tmp / "repo", self.tmp / "wt"
        support.copy_repositories(self.tmp, build)
        self.cfg = config.load(self.root)
        env = {
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "FAKE_DIR": str(self.state),
            "FAKE_WT": str(self.wt),
        }
        patcher = patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        for var in ("FAKE_EXIT_FAILS", "AGENT_NAME", "FAKE_HERDR_095", "FAKE_EXIT_DIALOG"):
            os.environ.pop(var, None)
        gh = bin_dir / "gh"
        gh.write_text(FAKE_GH)
        gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
        self.cli = []
        self.fail_cli, self.fail_code = None, 1

    def fake_cli(self, cfg, *args):
        self.cli.append(list(args))
        if args[0] == self.fail_cli:
            return self.fail_code
        # like the real CLI, which reads ravdo.toml anew: no command, exit 2
        empty = not check.command_for(config.load(cfg.root), "format", False)
        return 2 if args[0] == "format" and empty else 0

    def finish(self, *args, push=None, verb="finish"):
        out, err = io.StringIO(), io.StringIO()
        pushed = []
        real = worker_common.git_run

        def spy(cwd, *a):
            if a[0] == "push":
                pushed.append(a)
                self.head_at_push = real(cwd, "log", "-1", "--format=%s")[1]
                return 0, ""
            return real(cwd, *a)

        if push is not None:
            self.cfg.data.setdefault("policy", {})["push_after_integrate"] = push
        with (
            patch.object(worker_common, "run_cli", self.fake_cli),
            patch.object(worker_common, "git_run", spy),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            rc = worker.main(self.cfg, [verb, *args])
        self.pushed = pushed
        return rc, out.getvalue(), err.getvalue()

    def herdr_calls(self):
        path = self.state / "calls.jsonl"
        return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


class FinishTest(FinishBase):
    def test_success_runs_the_steps_in_order_and_cleans_up(self):
        rc, out, err = self.finish("RV-33", "--delete-branch")
        self.assertEqual(rc, 0, err)
        self.assertEqual(
            [c[0] if c[0] != "telemetry" else " ".join(c[:2]) for c in self.cli],
            ["format", "check", "telemetry outcome", "telemetry harvest"],
        )
        self.assertEqual(self.cli[1], ["check", "--full"])
        self.assertEqual(self.cli[2], ["telemetry", "outcome", "RV-33", "check_full", "true"])
        self.assertEqual(self.cli[3], ["telemetry", "harvest", "RV-33"])
        calls = [c for c in self.herdr_calls() if c != ["workspace", "list"]]
        self.assertEqual(calls[0], ["agent", "exit", "rv33"])
        self.assertIn(["workspace", "close", "w9", "--group"], calls)
        self.assertFalse(self.wt.exists())
        self.assertEqual(git(self.root, "branch", "--list", "feat/rv-33-slug").strip(), "")
        self.assertTrue((self.root / "b.txt").is_file())
        self.assertEqual(len(git(self.root, "log", "-1", "--format=%P").split()), 2)
        for left in ("reachab", "Final Summary", "CIR", "follow-up", "Done"):
            self.assertIn(left, out)

    def test_harvest_comes_before_the_worktree_is_removed(self):
        seen = []

        def cli(cfg, *args):
            seen.append((args[:2], self.wt.exists()))
            return 0

        self.fake_cli = cli
        self.assertEqual(self.finish("RV-33")[0], 0)
        self.assertIn((("telemetry", "harvest"), True), seen)

    def test_auto_share_runs_right_after_harvest_and_before_the_worktree_goes(self):
        self.cfg.data.setdefault("telemetry", {})["share"] = "auto"
        seen = []

        def cli(cfg, *args):
            seen.append((list(args[:2]), self.wt.exists()))
            return 0

        self.fake_cli = cli
        self.assertEqual(self.finish("RV-33")[0], 0)
        names = [a for a, _ in seen if a[0] == "telemetry"]
        self.assertEqual(
            names, [["telemetry", "outcome"], ["telemetry", "harvest"], ["telemetry", "share"]]
        )
        self.assertIn((["telemetry", "share"], True), seen)

    def test_share_is_not_run_by_default(self):
        self.assertEqual(self.cfg.get("telemetry", "share"), "ask")
        self.assertEqual(self.finish("RV-33")[0], 0)
        self.assertNotIn(["telemetry", "share"], [c[:2] for c in self.cli])

    def test_failed_auto_share_stops_before_removing_the_worktree(self):
        self.cfg.data.setdefault("telemetry", {})["share"] = "auto"
        self.fake_cli = lambda cfg, *args: 1 if args[:2] == ("telemetry", "share") else 0
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 1)
        self.assertIn("telemetry share failed", err)
        self.assertTrue(self.wt.exists())

    def task_file_notes(self, root_note, worker_note, *names):
        """Both sides edit the same task files after the branch point, as in wave 1."""
        names = names or ("backlog/tasks/rv-33 - Slice.md",)
        base = "---\nupdated_date: 1\n---\n## Notes\n"
        (self.root / "backlog/tasks").mkdir(parents=True)
        for name in names:
            (self.root / name).write_text(base)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "task")
        git(self.wt, "merge", "-q", "main")
        for name in names:
            (self.wt / name).write_text(base.replace("1", "3") + worker_note)
        git(self.wt, "commit", "-qam", "worker note")
        for name in names:
            (self.root / name).write_text(base.replace("1", "2") + root_note)
        git(self.root, "commit", "-qam", "claim")
        return names[0]

    def test_a_worker_note_on_the_task_file_does_not_stop_finish(self):
        name = self.task_file_notes("claim note\n", "worker note\n")
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertIn("claim note", (self.root / name).read_text())
        self.assertNotIn("worker note", (self.root / name).read_text())
        self.assertIn(name, out)
        self.assertEqual(git(self.root, "status", "--porcelain", "--untracked-files=no"), "")
        self.assertTrue((self.root / "b.txt").is_file())

    def test_every_conflicted_task_file_of_a_multi_task_branch_keeps_main(self):
        names = ("backlog/tasks/rv-33 - Slice.md", "backlog/tasks/rv-34 - Next.md")
        self.task_file_notes("claim note\n", "worker note\n", *names)
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        for name in names:
            self.assertIn("claim note", (self.root / name).read_text())
            self.assertIn(name, out)
        self.assertEqual(git(self.root, "status", "--porcelain", "--untracked-files=no"), "")

    def test_another_conflicting_file_still_stops_finish(self):
        self.task_file_notes("claim note\n", "worker note\n")
        (self.root / "b.txt").write_text("other\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "main side")
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 1)
        self.assertIn("b.txt", err)

    def test_conflict_stops_before_anything_else_and_cleans_nothing(self):
        (self.root / "b.txt").write_text("other\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "main side")
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 1)
        self.assertIn("unmerged", err)
        self.assertEqual(self.cli, [])
        self.assertEqual(self.herdr_calls(), [])
        self.assertTrue(self.wt.exists())
        self.assertTrue(git(self.root, "branch", "--list", "feat/rv-33-slug").strip())

    def test_failed_check_is_recorded_and_stops_without_cleanup(self):
        self.fail_cli = "check"
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 1)
        self.assertIn("check --full failed", err)
        self.assertEqual([c[0] for c in self.cli], ["format", "check", "telemetry"])
        self.assertEqual(self.cli[2], ["telemetry", "outcome", "RV-33", "check_full", "false"])
        self.assertEqual(self.herdr_calls(), [])
        self.assertTrue(self.wt.exists())

    def commit_toml(self, repo, text):
        (repo / "ravdo.toml").write_text(text)
        git(repo, "commit", "-qm", "change the settings", "ravdo.toml")

    def test_an_empty_format_command_is_said_and_skipped(self):
        self.commit_toml(self.root, NO_FORMAT)
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertIn("format is not configured", out)
        self.assertNotIn(["format"], self.cli)
        self.assertEqual(self.cli[0], ["check", "--full"])
        self.assertFalse(self.wt.exists())

    def test_a_format_step_that_its_wrapper_skips_completes(self):
        tool = support.REPO / "framework/presets/node/node-tool"
        # The note goes to the ignored reports/, to be read here and keep the test output quiet.
        command = f"mkdir -p reports; sh '{tool}' format 2>reports/format.txt"
        self.commit_toml(self.root, TOML.replace('"true"', f'"{command}"'))
        (self.root / "package.json").write_text('{"name": "demo", "version": "1.0.0"}\n')
        git(self.root, "add", "package.json")
        git(self.root, "commit", "-qm", "a package without scripts")
        recorded, notes = self.fake_cli, []

        def cli(cfg, *args):
            rc = recorded(cfg, *args)
            if args == ("format",):
                rc = check.passthrough_main(cfg, "format", [])
                notes.append((cfg.root / "reports/format.txt").read_text())
            return rc

        self.fake_cli = cli
        self.cfg = config.load(self.root)
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertIn("format skipped", "".join(notes))
        self.assertIn(["check", "--full"], self.cli)
        self.assertFalse(self.wt.exists())

    def test_a_configured_format_that_fails_stops_finish(self):
        self.fail_cli, self.fail_code = "format", 2  # a formatter may exit 2 itself
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 1)
        self.assertIn("format failed", err)
        self.assertEqual(self.cli, [["format"]])
        self.assertTrue(self.wt.exists())

    def test_a_merged_but_not_closed_out_branch_completes_without_format(self):
        self.commit_toml(self.root, NO_FORMAT)
        git(self.root, "merge", "-q", "--no-ff", "--no-edit", "feat/rv-33-slug")
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(git(self.root, "log", "--merges", "--format=%H").split()), 1)
        self.assertFalse(self.wt.exists())

    def test_a_branch_that_removes_format_is_read_after_the_merge(self):
        self.commit_toml(self.wt, NO_FORMAT)
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertNotIn(["format"], self.cli)

    def test_a_branch_that_adds_format_is_read_after_the_merge(self):
        self.commit_toml(self.root, NO_FORMAT)
        git(self.wt, "merge", "-q", "--no-edit", "main")
        self.commit_toml(self.wt, TOML)
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.cli[0], ["format"])

    def test_failed_agent_exit_keeps_the_worktree_and_skips_harvest(self):
        os.environ["FAKE_EXIT_FAILS"] = "1"
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 1)
        self.assertIn("exit", err)
        self.assertNotIn(["telemetry", "harvest", "RV-33"], self.cli)
        self.assertTrue(self.wt.exists())

    def commit_record(self, cwd, text='{"CHANGELOG.md": {"1.0.0": "synthetic"}}\n'):
        (cwd / ".ravdo-changelog.json").write_text(text)
        git(cwd, "add", "-A")
        git(cwd, "commit", "-qm", "accept")

    def record_on_both_sides(self):
        """The record exists at the branch point."""
        self.commit_record(self.root, "{}\n")
        git(self.wt, "merge", "-q", "main")

    def assert_stopped_before_the_merge(self, head, result):
        rc, out, err = result
        self.assertEqual(rc, 1, out)
        self.assertIn(".ravdo-changelog.json", err)
        self.assertIn("--changelog-reviewed", err)
        self.assertIn("git diff HEAD...feat/rv-33-slug -- .ravdo-changelog.json", err)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), head)
        self.assertEqual(git(self.root, "status", "--porcelain", "--untracked-files=no"), "")
        self.assertEqual(self.cli, [])
        self.assertEqual(self.herdr_calls(), [])
        self.assertTrue(self.wt.exists())

    def test_a_branch_that_changes_the_changelog_record_stops_before_the_merge(self):
        self.commit_record(self.wt)
        head = git(self.root, "rev-parse", "HEAD")
        self.assert_stopped_before_the_merge(head, self.finish("RV-33", push=True))
        self.assertEqual(self.pushed, [])

    def test_a_branch_that_deletes_the_changelog_record_stops_too(self):
        self.record_on_both_sides()
        git(self.wt, "rm", "-q", ".ravdo-changelog.json")
        git(self.wt, "commit", "-qm", "drop")
        head = git(self.root, "rev-parse", "HEAD")
        self.assert_stopped_before_the_merge(head, self.finish("RV-33"))

    def test_changelog_reviewed_lets_the_changed_record_merge(self):
        self.commit_record(self.wt)
        rc, out, err = self.finish("RV-33", "--changelog-reviewed")
        self.assertEqual(rc, 0, err)
        self.assertTrue((self.root / ".ravdo-changelog.json").is_file())
        self.assertFalse(self.wt.exists())
        self.assertIn(".ravdo-changelog.json", out)

    def test_a_record_change_on_main_alone_does_not_stop_finish(self):
        self.record_on_both_sides()
        self.commit_record(self.root)
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertNotIn(".ravdo-changelog.json", out + err)

    def test_a_record_change_the_branch_merged_from_main_does_not_stop_finish(self):
        self.commit_record(self.root)
        git(self.wt, "merge", "-q", "--no-edit", "main")
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)

    def test_changelog_reviewed_is_only_a_finish_flag(self):
        for verb in ("close", "commit"):
            rc, out, err = self.finish("RV-33", "--changelog-reviewed", verb=verb)
            self.assertEqual(rc, 2, verb)
            self.assertIn("usage", err)
        self.assertEqual(self.herdr_calls(), [])
        self.assertTrue(self.wt.exists())

    def test_never_pushes_when_policy_says_no(self):
        self.assertEqual(self.finish("RV-33", push=False)[0], 0)
        self.assertEqual(self.pushed, [])

    def test_pushes_last_only_when_policy_allows(self):
        rc, out, err = self.finish("RV-33", push=True)
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.pushed, [("push",)])
        self.assertFalse(self.wt.exists())

    def with_upstream(self):
        """Give main an upstream at the base commit, so a push has a known 'before'."""
        remote = self.tmp / "remote.git"
        git(self.tmp, "init", "-q", "--bare", str(remote))
        git(self.root, "remote", "add", "origin", str(remote))
        git(self.root, "push", "-q", "-u", "origin", "main")

    def gh_answers(self, *answers):
        (self.state / "gh.json").write_text(json.dumps(list(answers)))

    def gh_calls(self):
        path = self.state / "gh_calls.jsonl"
        return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []

    def finish_ci(self, wait=0.05, **kw):
        with (
            patch.object(worker_finish, "CI_POLL_SECONDS", 0),
            patch.object(worker_finish, "CI_WAIT_SECONDS", wait),
        ):
            return self.finish("RV-33", push=True, **kw)

    def test_push_reads_the_ci_run_for_the_pushed_commit(self):
        self.with_upstream()
        self.gh_answers(
            [{"status": "in_progress", "conclusion": "", "url": "u/1", "name": "ci"}],
            [{"status": "completed", "conclusion": "success", "url": "u/1", "name": "ci"}],
        )
        rc, out, err = self.finish_ci(wait=30)
        self.assertEqual(rc, 0, err)
        head = git(self.root, "rev-parse", "HEAD").strip()
        call = self.gh_calls()[0]
        self.assertEqual(call[:2], ["run", "list"])
        self.assertEqual(call[call.index("--commit") + 1], head)
        self.assertIn("CI passed", out)
        self.assertIn("u/1", out)

    def test_failed_ci_run_is_reported_and_fails_the_command(self):
        self.with_upstream()
        self.gh_answers([{"status": "completed", "conclusion": "failure", "url": "u/2"}])
        rc, out, err = self.finish_ci()
        self.assertEqual(rc, 1)
        self.assertIn("CI failed", out + err)
        self.assertIn("u/2", out + err)

    def test_canceled_ci_run_is_neither_pass_nor_failure(self):
        self.with_upstream()
        value = "cancel" + "led"  # the spelling gh reports
        self.gh_answers([{"status": "completed", "conclusion": value, "url": "u/3"}])
        rc, out, err = self.finish_ci()
        self.assertEqual(rc, 0, err)
        self.assertIn("canceled", out)
        self.assertNotIn("CI passed", out)

    def read_runs(self, *runs):
        """read_ci on finished runs, each (name, conclusion); the url is the name."""
        self.gh_answers(
            [{"status": "completed", "conclusion": c, "url": n, "name": n} for n, c in runs]
        )
        return worker_finish.read_ci(self.cfg, "0" * 40)

    def test_canceled_run_beside_a_successful_one_is_not_a_pass(self):
        lost, scan = ("ci", "cancel" + "led"), ("scan", "success")
        for runs in ((lost, scan), (scan, lost)):
            with self.subTest(runs=runs):
                self.assertEqual(self.read_runs(*runs), ("canceled", "ci"))

    def test_canceled_run_that_the_same_workflow_replaced_does_not_hide_a_pass(self):
        runs = ("ci", "success"), ("ci", "cancel" + "led"), ("docs", "skipped")
        self.assertEqual(self.read_runs(*runs)[0], "passed")

    def test_success_with_skipped_passes_and_a_failure_wins_over_canceled(self):
        self.assertEqual(self.read_runs(("ci", "success"), ("docs", "skipped"))[0], "passed")
        self.assertEqual(self.read_runs(("docs", "skipped"))[0], "passed")
        runs = ("scan", "success"), ("ci", "cancel" + "led"), ("e2e", "failure")
        self.assertEqual(self.read_runs(*runs), ("failed", "e2e"))

    def test_missing_gh_says_ci_was_not_read(self):
        self.with_upstream()
        with patch.object(worker_finish.shutil, "which", lambda name: None):
            rc, out, err = self.finish_ci()
        self.assertEqual(rc, 0, err)
        self.assertIn("CI was not read", out)
        self.assertNotIn("CI passed", out)

    def test_unauthenticated_gh_says_ci_was_not_read(self):
        self.with_upstream()  # the fake gh exits 1 without answers
        rc, out, err = self.finish_ci()
        self.assertEqual(rc, 0, err)
        self.assertIn("CI was not read", out)
        self.assertNotIn("CI passed", out)

    def test_no_run_before_the_wait_ends_says_ci_was_not_read(self):
        self.with_upstream()
        self.gh_answers([])
        rc, out, err = self.finish_ci()
        self.assertEqual(rc, 0, err)
        self.assertIn("CI was not read", out)

    def test_unfinished_run_at_the_deadline_is_not_a_pass(self):
        self.with_upstream()
        self.gh_answers([{"status": "in_progress", "conclusion": "", "url": "u/4"}])
        rc, out, err = self.finish_ci()
        self.assertEqual(rc, 0, err)
        self.assertIn("CI was not read", out)
        self.assertNotIn("CI passed", out)

    def test_docs_only_push_skips_the_ci_wait(self):
        (self.wt / "b.txt").unlink()
        (self.wt / "backlog").mkdir()
        (self.wt / "backlog" / "t.md").write_text("x\n")
        (self.wt / "docs").mkdir()
        (self.wt / "docs" / "d.md").write_text("x\n")
        git(self.wt, "add", "-A")
        git(self.wt, "commit", "-qm", "docs only")
        self.with_upstream()
        self.gh_answers([{"status": "completed", "conclusion": "success", "url": "u"}])
        rc, out, err = self.finish_ci()
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.gh_calls(), [])
        self.assertIn("skipped the CI wait", out)

    def test_push_touching_code_does_not_skip(self):
        self.with_upstream()
        self.gh_answers([{"status": "completed", "conclusion": "success", "url": "u"}])
        self.finish_ci()
        self.assertTrue(self.gh_calls())

    def test_unknown_upstream_never_skips(self):
        self.gh_answers([{"status": "completed", "conclusion": "success", "url": "u"}])
        rc, out, err = self.finish_ci()  # no remote: the pushed range is unknown
        self.assertEqual(rc, 0, err)
        self.assertTrue(self.gh_calls())

    def test_no_push_no_ci_read(self):
        self.with_upstream()
        self.gh_answers([{"status": "completed", "conclusion": "success", "url": "u"}])
        self.assertEqual(self.finish("RV-33", push=False)[0], 0)
        self.assertEqual(self.gh_calls(), [])

    def older_task_with_a_new_fix(self) -> store.Store:
        """RV-12 merged and recorded with no fix; a fix for it then lands on main."""
        (self.root / ".gitignore").write_text("reports/\ntelemetry/\n")
        git(self.root, "commit", "-qam", "ignore telemetry")
        git(self.root, "commit", "-q", "--allow-empty", "-m", "Merge branch 'feat/rv-12-old'")
        db = store.Store(self.root)
        db.append(store.ATTEMPTS, {"id": "claude:old", "kind": "attempt", "task": "RV-12"})
        self.real_telemetry(self.cfg, "telemetry", "harvest", "RV-12")
        self.assertEqual(report.fold_outcomes(db)["RV-12"]["post_merge_fixes"], 0)
        git(self.root, "commit", "-q", "--allow-empty", "-m", "Fix RV-12 crash")
        self.fake_cli = self.real_telemetry
        return db

    def real_telemetry(self, cfg, *args):
        """Telemetry runs for real (with no session logs); other subcommands succeed."""
        if args[0] != "telemetry":
            return 0
        logs = self.tmp / "no-logs"
        return telemetry.main(list(args[1:]), cfg, claude=logs, codex=logs)

    def assert_older_task_refreshed(self, db):
        folded = report.fold_outcomes(db)["RV-12"]
        self.assertEqual((folded["post_merge_fixes"], folded["regression"]), (1, True))

    def test_finish_updates_post_merge_fixes_of_an_older_task(self):
        db = self.older_task_with_a_new_fix()
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assert_older_task_refreshed(db)

    def test_close_updates_post_merge_fixes_of_an_older_task(self):
        db = self.older_task_with_a_new_fix()
        self.merge_by_hand()
        rc, out, err = self.finish("RV-33", verb="close")
        self.assertEqual(rc, 0, err)
        self.assert_older_task_refreshed(db)

    def test_finish_keeps_the_branch_without_the_flag(self):
        self.assertEqual(self.finish("RV-33")[0], 0)
        self.assertTrue(git(self.root, "branch", "--list", "feat/rv-33-slug").strip())

    def merge_by_hand(self):
        git(self.root, "merge", "-q", "--no-ff", "-m", "merge", "feat/rv-33-slug")

    def test_close_refuses_an_unmerged_branch(self):
        rc, out, err = self.finish("RV-33", verb="close")
        self.assertEqual(rc, 1)
        self.assertIn("not merged", err)
        self.assertEqual((self.cli, self.herdr_calls()), ([], []))
        self.assertTrue(self.wt.exists())

    def test_finish_tells_the_coordinator_to_read_and_commit_codex_changes(self):
        (self.root / ".git" / "info" / "exclude").write_text("*.local.*\n")
        rules = self.wt / ".codex" / "rules" / "worker.local.rules"
        rules.parent.mkdir(parents=True)
        rules.write_text("")
        (self.wt / "stray.txt").write_text("x\n")
        head = git(self.root, "rev-parse", "HEAD")
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 1)
        read, commit = err.find("diff HEAD"), err.find(" commit`")
        self.assertTrue(0 <= read < commit, err)
        self.assertIn("status --short -uall", err)
        self.assertIn(".aws", err)
        self.assertIn(".ravdo/docs/process/delegation.md", err)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), head)
        self.assertEqual((self.cli, self.herdr_calls()), ([], []))
        git(self.wt, "add", "-A")
        git(self.wt, "commit", "-qm", "coordinator commits the Codex work")
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)

    def test_close_refuses_a_dirty_worktree(self):
        self.merge_by_hand()
        (self.wt / "stray.txt").write_text("x\n")
        rc, out, err = self.finish("RV-33", verb="close")
        self.assertEqual(rc, 1)
        self.assertIn("dirty", err)
        self.assertEqual((self.cli, self.herdr_calls()), ([], []))
        self.assertTrue(self.wt.exists())

    def test_close_exits_harvests_removes_and_closes_with_group_keeping_the_branch(self):
        self.merge_by_hand()
        rc, out, err = self.finish("RV-33", verb="close")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.cli, [["telemetry", "harvest", "RV-33"]])
        calls = [c for c in self.herdr_calls() if c != ["workspace", "list"]]
        self.assertEqual(
            calls, [["agent", "exit", "rv33"], ["workspace", "close", "w9", "--group"]]
        )
        self.assertFalse(self.wt.exists())
        self.assertTrue(git(self.root, "branch", "--list", "feat/rv-33-slug").strip())

    def test_close_on_herdr_095_exits_with_a_prompt_and_finds_the_workspace(self):
        os.environ["FAKE_HERDR_095"] = "1"
        self.merge_by_hand()
        rc, out, err = self.finish("RV-33", verb="close")
        self.assertEqual(rc, 0, err)
        calls = self.herdr_calls()
        self.assertIn(["agent", "prompt", "rv33", "/exit"], calls)
        self.assertLess(
            calls.index(["agent", "prompt", "rv33", "/exit"]),
            next(i for i, c in enumerate(calls) if c[:1] == ["worktree"]),
        )
        self.assertIn(["workspace", "close", "w9", "--group"], calls)
        self.assertEqual(self.cli, [["telemetry", "harvest", "RV-33"]])
        self.assertFalse(self.wt.exists())

    def exit_with_dialog(self, screen):
        """Close on Herdr 0.9.5 where /exit leaves the agent up behind `screen`."""
        os.environ["FAKE_HERDR_095"] = "1"
        os.environ["FAKE_EXIT_DIALOG"] = screen
        self.merge_by_hand()
        with (
            patch.object(launcher_herdr, "EXIT_WAIT_SECONDS", 3),
            patch.object(launcher_herdr.time, "sleep", lambda _s: None),
        ):
            return self.finish("RV-33", verb="close")

    def test_close_answers_the_background_work_dialog_with_enter_once(self):
        rc, out, err = self.exit_with_dialog(BACKGROUND_DIALOG)
        self.assertEqual(rc, 0, err)
        calls = self.herdr_calls()
        self.assertEqual(calls.count(["agent", "send-keys", "rv33", "enter"]), 1)
        self.assertIn(["agent", "read", "rv33", "--source", "visible"], calls)
        self.assertLess(
            calls.index(["agent", "send-keys", "rv33", "enter"]),
            next(i for i, c in enumerate(calls) if c[:1] == ["worktree"]),
        )
        self.assertFalse(self.wt.exists())

    def test_close_sends_no_key_when_the_cursor_is_not_on_exit_and_stop(self):
        moved = BACKGROUND_DIALOG.replace("❯ 1.", "  1.").replace("  3. Stay", "❯ 3. Stay")
        rc, out, err = self.exit_with_dialog(moved)
        self.assertEqual(rc, 1)
        self.assertIn("still running", err)
        self.assertNotIn("send-keys", [c[1] for c in self.herdr_calls() if len(c) > 1])
        self.assertTrue(self.wt.exists())

    def test_close_sends_no_key_for_any_other_screen(self):
        rc, out, err = self.exit_with_dialog("Allow this tool?\n  ❯ 1. Yes\n    2. No")
        self.assertEqual(rc, 1)
        self.assertIn("still running", err)
        self.assertNotIn("send-keys", [c[1] for c in self.herdr_calls() if len(c) > 1])
        self.assertTrue(self.wt.exists())

    def adapter_exe(self, name, verbs, answer):
        """A bring-your-own adapter that lists `verbs` and gives `answer` to all of them."""
        exe = self.tmp / name
        listed = {"protocol": 1, "name": name, "verbs": ["capabilities", *verbs]}
        exe.write_text(
            "#!/usr/bin/env python3\nimport json, sys\n"
            f"print(json.dumps({listed!r} if sys.argv[1] == 'capabilities' else {answer!r}))\n"
        )
        exe.chmod(0o755)
        return str(exe)

    def test_a_launcher_without_stop_and_no_monitor_is_refused_before_the_merge(self):
        self.cfg.data["worker"] = {"launcher": self.adapter_exe("byo", ["launch"], {})}
        head = git(self.root, "rev-parse", "HEAD")
        rc, _, err = self.finish("RV-33")
        self.assertEqual(rc, 1)
        self.assertIn("byo does not list `stop`", err)
        self.assertIn("[worker] monitor", err)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), head)
        self.assertEqual(self.cli, [])
        self.assertTrue(self.wt.exists())

    def test_a_launcher_that_cannot_be_found_stops_finish_before_the_merge(self):
        self.cfg.data["worker"] = {"launcher": str(self.root / "no-such-launcher")}
        before = git(self.root, "rev-parse", "HEAD")
        rc, _, err = self.finish("RV-33")
        self.assertEqual(rc, 1, err)
        self.assertIn("no-such-launcher", err)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), before)
        self.assertTrue(self.wt.exists())

    def test_a_launcher_without_stop_needs_its_monitor_to_say_gone(self):
        self.merge_by_hand()
        byo = self.adapter_exe("byo", ["launch"], {})
        for status, rc_wanted in (("idle", 1), ("gone", 0)):
            probe = self.adapter_exe("probe", ["status"], {"status": status})
            self.cfg.data["worker"] = {"launcher": byo, "monitor": probe}
            rc, _, err = self.finish("RV-33", verb="close")
            self.assertEqual((rc, self.wt.exists()), (rc_wanted, bool(rc_wanted)), err)
        self.assertEqual(self.herdr_calls(), [])

    def test_close_deletes_the_merged_branch_only_with_the_flag(self):
        self.merge_by_hand()
        rc, out, err = self.finish("RV-33", "--delete-branch", verb="close")
        self.assertEqual(rc, 0, err)
        self.assertEqual(git(self.root, "branch", "--list", "feat/rv-33-slug").strip(), "")

    def dirty_board(self, extra=False):
        """Board and records edits as the coordinator's hand or `records sync` leaves them."""
        (self.root / "backlog/tasks").mkdir(parents=True, exist_ok=True)
        (self.root / "docs/records/cir").mkdir(parents=True, exist_ok=True)
        (self.root / "backlog/tasks/rv-33 - Slice.md").write_text("done\n")
        (self.root / "docs/records/cir/0001-slice.md").write_text("cir\n")
        if extra:
            (self.root / "a.txt").write_text("unrelated edit\n")

    def committed_files(self):
        return git(self.root, "show", "--name-only", "--format=", "HEAD").splitlines()

    def test_finish_commits_board_and_records_changes_and_leaves_a_clean_tree(self):
        def cli(cfg, *args):
            if args[0] == "format":
                self.dirty_board()
            return 0

        self.fake_cli = cli
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertEqual(git(self.root, "status", "--porcelain"), "")
        self.assertEqual(
            sorted(self.committed_files()),
            ["backlog/tasks/rv-33 - Slice.md", "docs/records/cir/0001-slice.md"],
        )
        self.assertIn("RV-33", git(self.root, "log", "-1", "--format=%s"))
        self.assertNotIn("commit the board and records", out)

    def test_finish_commits_only_board_and_records_paths(self):
        def cli(cfg, *args):
            if args[0] == "format":
                self.dirty_board(extra=True)
            return 0

        self.fake_cli = cli
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertNotIn("a.txt", self.committed_files())
        self.assertEqual(git(self.root, "status", "--porcelain").strip(), "M a.txt")
        self.assertIn("a.txt", out)  # the leftover is named, not hidden

    def test_finish_without_board_changes_adds_no_commit(self):
        before = git(self.root, "rev-list", "--count", "main").strip()
        self.assertEqual(self.finish("RV-33")[0], 0)
        merged = int(before) + 2  # the worker's commit and the merge commit
        self.assertEqual(git(self.root, "rev-list", "--count", "main").strip(), str(merged))

    def test_finish_commits_the_board_before_it_pushes(self):
        def cli(cfg, *args):
            if args[0] == "format":
                self.dirty_board()
            return 0

        self.fake_cli = cli
        rc, out, err = self.finish("RV-33", push=True)
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.pushed, [("push",)])
        self.assertIn("RV-33", self.head_at_push)
        self.assertIn("board", self.head_at_push)
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_close_commits_board_and_records_changes(self):
        self.merge_by_hand()
        self.dirty_board()
        rc, out, err = self.finish("RV-33", verb="close")
        self.assertEqual(rc, 0, err)
        self.assertEqual(git(self.root, "status", "--porcelain"), "")
        self.assertEqual(len(self.committed_files()), 2)

    def test_a_project_without_docs_records_still_commits_the_board(self):
        def cli(cfg, *args):
            if args[0] == "format":
                (self.root / "backlog").mkdir()
                (self.root / "backlog/note.md").write_text("n\n")
            return 0

        self.fake_cli = cli
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.committed_files(), ["backlog/note.md"])

    def test_failed_close_out_does_not_commit_the_board(self):
        os.environ["FAKE_EXIT_FAILS"] = "1"
        self.merge_by_hand()
        self.dirty_board()
        rc, out, err = self.finish("RV-33", verb="close")
        self.assertEqual(rc, 1)
        self.assertIn("??", git(self.root, "status", "--porcelain"))

    def write_handoff(self, text="# RV-33\n\nHANDOFF COMPLETE\n"):
        (self.wt / "reports").mkdir(exist_ok=True)
        (self.wt / "reports/rv-33-handoff.md").write_text(text)

    def test_finish_keeps_the_handoff_in_the_main_checkouts_reports_and_prints_its_path(self):
        self.write_handoff("# RV-33\n\nCIR draft\n\nHANDOFF COMPLETE\n")
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        kept = self.root / "reports/rv-33-handoff.md"
        self.assertFalse(self.wt.exists())
        self.assertIn("CIR draft", kept.read_text())
        self.assertIn(str(kept), out)
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_the_handoff_is_copied_before_the_worktree_is_removed(self):
        self.write_handoff()
        seen = []
        real = worker_common.git_run

        def spy(cwd, *a):
            if a[:2] == ("worktree", "remove"):
                seen.append((self.root / "reports/rv-33-handoff.md").is_file())
            return real(cwd, *a)

        with patch.object(worker_common, "git_run", spy):
            self.merge_by_hand()
            self.assertEqual(self.finish("RV-33", verb="close")[0], 0)
        self.assertEqual(seen, [True])

    def test_close_keeps_the_handoff_too(self):
        self.write_handoff()
        self.merge_by_hand()
        rc, out, err = self.finish("RV-33", verb="close")
        self.assertEqual(rc, 0, err)
        self.assertTrue((self.root / "reports/rv-33-handoff.md").is_file())

    def test_a_missing_handoff_is_noted_and_does_not_stop_the_close_out(self):
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertIn("no handoff", out)
        self.assertFalse(self.wt.exists())

    def test_a_failed_close_out_before_removal_copies_nothing(self):
        self.write_handoff()
        os.environ["FAKE_EXIT_FAILS"] = "1"
        self.merge_by_hand()
        self.assertEqual(self.finish("RV-33", verb="close")[0], 1)
        self.assertFalse((self.root / "reports/rv-33-handoff.md").exists())

    def adapters(self, board=None, records=None):
        """Select synthetic board and records adapters whose capabilities carry these fields."""
        lines = []
        for seam, key, caps in (("board", "backend", board), ("records", "store", records)):
            if caps is None:
                continue
            exe = self.root / f"fake-{seam}"
            exe.write_text(FAKE_ADAPTER.replace("CAPS", repr(caps)))
            exe.chmod(exe.stat().st_mode | stat.S_IXUSR)
            lines.append(f'[{seam}]\n{key} = "./fake-{seam}"\n')
        (self.root / "ravdo.toml").write_text(TOML + "".join(lines))
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "select adapters")
        self.cfg = config.load(self.root)

    def dirty(self, *paths):
        for rel in paths:
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.root / rel).write_text("edit\n")

    def test_finish_commits_the_paths_the_board_and_records_adapters_advertise(self):
        self.adapters(board={"paths": ["tracker"]}, records={"paths": ["decisions"]})

        def cli(cfg, *args):
            if args[0] == "format":
                self.dirty("tracker/rv-33.json", "decisions/cir-1.json", "backlog/stray.md")
            return 0

        self.fake_cli = cli
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertEqual(
            sorted(self.committed_files()), ["decisions/cir-1.json", "tracker/rv-33.json"]
        )
        self.assertIn("backlog/", git(self.root, "status", "--porcelain"))  # not advertised

    def test_adapters_without_paths_fall_back_to_backlog_and_docs_records(self):
        self.adapters(board={}, records={})
        self.merge_by_hand()
        self.dirty_board()
        rc, out, err = self.finish("RV-33", verb="close")
        self.assertEqual(rc, 0, err)
        self.assertEqual(git(self.root, "status", "--porcelain"), "")
        self.assertEqual(len(self.committed_files()), 2)

    def test_an_unsafe_advertised_path_stops_finish_before_the_merge(self):
        for bad in (["../outside"], ["/abs"], "backlog", [3]):
            with self.subTest(bad=bad):
                self.adapters(board={"paths": bad})
                head = git(self.root, "rev-parse", "HEAD")
                rc, out, err = self.finish("RV-33")
                self.assertEqual(rc, 1)
                self.assertIn("paths", err)
                self.assertEqual(git(self.root, "rev-parse", "HEAD"), head)
                self.assertEqual(self.cli, [])

    def test_an_unavailable_board_adapter_stops_finish_before_the_merge(self):
        (self.root / "ravdo.toml").write_text(TOML + '[board]\nbackend = "./none"\n')
        git(self.root, "commit", "-qam", "missing board")
        self.cfg = config.load(self.root)
        head = git(self.root, "rev-parse", "HEAD")
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 1)
        self.assertIn("board", err)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), head)
        self.assertTrue(self.wt.exists())

    def test_no_existing_board_path_commits_nothing_else(self):
        self.adapters(board={"paths": ["tracker"]}, records={"paths": ["decisions"]})
        self.merge_by_hand()
        self.dirty("a.txt")
        before = git(self.root, "rev-parse", "HEAD")
        rc, out, err = self.finish("RV-33", verb="close")
        self.assertEqual(rc, 0, err)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), before)
        self.assertIn("a.txt", git(self.root, "status", "--porcelain"))

    def test_commit_verb_commits_post_finish_board_and_records_edits(self):
        self.assertEqual(self.finish("RV-33")[0], 0)
        # A merge by hand brought two record links back; an upgrade has staged one's removal.
        folder = self.root / "backlog/decisions"
        folder.mkdir(parents=True)
        links = [folder / f"decision-adr-{n} - A.md" for n in (1, 2)]
        for link in links:
            link.symlink_to("../../a.txt")
        git(self.root, "add", "-A")
        (self.root / ".gitignore").write_text("reports/\n" + "\n".join(record_links.IGNORES))
        git(self.root, "add", ".gitignore")
        git(self.root, "commit", "-qm", "links")
        git(self.root, "rm", "-q", "--cached", str(links[0]))
        self.dirty_board()  # the CIR, ticked criteria and Done, after the close-out
        rc, out, err = self.finish("RV-33", verb="commit")
        self.assertEqual(rc, 0, err)
        self.assertNotIn("decision-adr", git(self.root, "ls-tree", "-r", "HEAD"))
        self.assertEqual(git(self.root, "status", "--porcelain"), "")
        self.assertEqual(len(self.committed_files()), 2)
        self.assertIn("RV-33", git(self.root, "log", "-1", "--format=%s"))

    def test_commit_verb_uses_the_advertised_paths(self):
        self.adapters(board={"paths": ["tracker"]})
        self.dirty("tracker/rv-33.json", "docs/records/cir/0001-slice.md")
        rc, out, err = self.finish("RV-33", verb="commit")
        self.assertEqual(rc, 0, err)
        self.assertEqual(
            sorted(self.committed_files()), ["docs/records/cir/0001-slice.md", "tracker/rv-33.json"]
        )

    def test_commit_verb_fails_and_names_what_it_left_dirty(self):
        self.dirty_board(extra=True)
        rc, out, err = self.finish("RV-33", verb="commit")
        self.assertEqual(rc, 1)
        self.assertNotIn("a.txt", self.committed_files())
        self.assertIn("a.txt", out + err)

    def test_commit_verb_without_changes_adds_no_commit(self):
        before = git(self.root, "rev-parse", "HEAD")
        rc, out, err = self.finish("RV-33", verb="commit")
        self.assertEqual(rc, 0, err)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), before)
        self.assertEqual(self.finish("XX-1", verb="commit")[0], 1)
        self.assertEqual(self.finish(verb="commit")[0], 2)

    def test_finish_points_at_the_commit_verb_for_later_edits(self):
        rc, out, err = self.finish("RV-33")
        self.assertEqual(rc, 0, err)
        self.assertIn("worker commit RV-33", out)

    def test_usage_and_unknown_task(self):
        self.assertEqual(self.finish()[0], 2)
        rc, out, err = self.finish("RV-999")
        self.assertEqual(rc, 1)
        self.assertIn("no worktree", err)
        self.assertEqual(self.cli, [])


if __name__ == "__main__":
    unittest.main()
