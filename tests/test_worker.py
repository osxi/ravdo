"""`ravdo worker launch|watch` against a fake `herdr` on PATH and a fake board backend.

The fake herdr logs every call as one JSON line and answers like the real CLI's JSON output.
Herdr's CLI output is not a stable API: the fields the module reads are pinned here.
"""

import contextlib
import io
import itertools
import json
import os
import re
import shutil
import stat
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import approvals, config, dispatch, launcher_herdr, worker, worker_sandbox

FAKE_HERDR = r"""#!/usr/bin/env python3
import json, os, sys
state = os.environ["FAKE_DIR"]
argv = sys.argv[1:]
with open(os.path.join(state, "calls.jsonl"), "a") as fh:
    fh.write(json.dumps(argv) + "\n")
def out(result):
    print(json.dumps({"result": result}))
if argv[:2] == ["workspace", "list"]:
    repo = os.environ["FAKE_REPO"]
    target = os.environ.get("FAKE_WS_REPO", repo)
    if os.environ.get("FAKE_HERDR_095"):  # 0.9.5: the repo root moved to `worktree list`
        out({"workspaces": [
            {"workspace_id": "w1", "focused": False},
            {"workspace_id": "w2", "focused": True}
        ]})
    else:
        out({"workspaces": [
            {"workspace_id": "w1", "focused": False, "worktree": {"repo_root": target}},
            {"workspace_id": "w2", "focused": True, "worktree": {"repo_root": target}}
        ]})
elif argv[:2] == ["worktree", "list"]:
    target = os.environ.get("FAKE_WS_REPO", os.environ["FAKE_REPO"])
    ws = argv[argv.index("--workspace") + 1]
    main = "w1" if os.environ.get("FAKE_FOCUS_LINKED") else ws  # w2 is a worker workspace
    out({"source": {"repo_root": target, "source_workspace_id": main}, "worktrees": []})
elif argv[:2] == ["worktree", "create"]:
    if os.environ.get("FAKE_FOCUS_LINKED") and argv[argv.index("--workspace") + 1] != "w1":
        print('{"error":{"code":"linked_worktree_source","message":"source is a worktree"}}')
        sys.exit(1)
    wt = os.environ["FAKE_WT"]
    os.makedirs(wt, exist_ok=True)
    out({"worktree": {"path": wt}, "root_pane": {"pane_id": "p1"}})
elif argv[:2] == ["agent", "start"]:
    marker = os.path.join(state, "trusted")
    if os.environ.get("FAKE_START_TRUST") and not os.path.exists(marker):
        print('{"error":{"code":"agent_not_ready","message":"blocked during startup"}}')
        sys.exit(1)
    if os.environ.get("FAKE_START_FAILS"):
        print("start failed", file=sys.stderr)
        sys.exit(1)
    out({})
elif argv[:2] == ["agent", "prompt"]:
    marker = os.path.join(state, "trusted")
    if os.environ.get("FAKE_TRUST_PROMPT") and not os.path.exists(marker):
        print('{"error": {"code": "agent_not_ready"}}')
        sys.exit(1)
    out({})
elif argv[:2] == ["pane", "close"]:
    if os.environ.get("FAKE_CLOSE_FAILS"):
        print("close failed", file=sys.stderr)
        sys.exit(1)
    out({})
elif argv[:2] == ["pane", "read"]:
    prompted = any(json.loads(x)[:2] == ["agent", "prompt"]
                   for x in open(os.path.join(state, "calls.jsonl")))
    late = os.environ.get("FAKE_LATE_SCREEN")
    print((late if prompted and late else os.environ.get("FAKE_SCREEN")) or "$ ")
elif argv[:2] == ["pane", "process-info"]:
    argv = json.loads(os.environ.get("FAKE_ARGV") or "[]")
    out({"process_info": {"foreground_processes": [{"argv": argv}]}})
elif argv[:2] == ["agent", "list"]:
    out({"agents": json.loads(os.environ.get("FAKE_AGENTS") or "[]")})
elif argv[:2] == ["agent", "rename"]:
    out({})
elif argv[:2] == ["agent", "send-keys"]:
    open(os.path.join(state, "trusted"), "w").close()
    out({})
elif argv[:2] == ["agent", "read"]:
    if os.environ.get("FAKE_READ_FAILS"):
        print("pane unavailable", file=sys.stderr)
        sys.exit(1)
    print(os.environ.get("FAKE_PANE") or "Do you trust the files in this folder?")
elif argv[:2] == ["agent", "wait"]:
    keyed = any(json.loads(x)[:2] == ["agent", "send-keys"]
                for x in open(os.path.join(state, "calls.jsonl")))
    mode = os.environ.get("FAKE_WAIT")  # never: stays idle; after_key: leaves idle on Enter
    if mode == "never" or (mode == "after_key" and not keyed):
        print("timed out waiting for the agent", file=sys.stderr)
        sys.exit(1)
    out({})
elif argv[:2] == ["agent", "get"]:
    path = os.path.join(state, "status")
    status = open(path).read().split() if os.path.exists(path) else []
    if not status:
        print("no such agent", file=sys.stderr)
        sys.exit(1)
    open(path, "w").write(" ".join(status[1:]))
    out({"agent": {"agent_status": status[0]}})
else:
    sys.exit(2)
"""

FAKE_BOARD = """#!/bin/sh
[ "$1" = cli ] || cat >/dev/null
case "$1 $2" in
  "capabilities "*) echo '{"protocol": 1, "name": "fake", "verbs": ["get"], "passthrough": true}' ;;
  "cli task")
    shift 2
    echo "$@" >> "$FAKE_DIR/claims.log"
    [ -n "$FAKE_CLI_FAILS" ] && { echo "boom" >&2; exit 1; }
    if [ -n "$FAKE_READS_STDIN" ]; then
      t=$(date +%s); read -t 2 x
      echo "waited $(( $(date +%s) - t ))" >> "$FAKE_DIR/stdin.log"
    fi
    [ -z "$FAKE_TASK_PATH" ] || echo "claimed" >> "$FAKE_REPO/$FAKE_TASK_PATH" ;;
  "get RV-8")
    if [ -n "$FAKE_TASK_PATH" ]; then
      printf '{"task": {"id": "RV-8", "title": "Worker launch and watch"}, '
      printf '"path": "%s"}\\n' "$FAKE_TASK_PATH"
    else
      echo '{"task": {"id": "RV-8", "title": "Worker launch and watch"}}'
    fi ;;
  "get RV-9") printf '%s\\n' '{"task": {"id": "RV-9", "title": "Asks first",
    "body": "## Open questions\\n- [ ] Which provider?\\n- [~] Name? deferred\\n"}}' ;;
  "get RV-10") printf '%s\\n' '{"task": {"id": "RV-10", "title": "Settled",
    "body": "## Open questions\\n- [x] Which? A\\n- [~] Name? deferred\\n"}}' ;;
  *) echo '{"error": "no task"}'; exit 1 ;;
esac
"""

TOML = (
    '[project]\nname = "demo"\nprefix = "rv"\n'
    '[board]\nbackend = "./ravdo-board-fake"\n'
    '[models]\nallowed = ["opus", "sonnet", "gpt-x"]\n'
)


def git(cwd, *args):
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True)


class WorkerTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp = support.mkdtemp()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        herdr = self.bin / "herdr"
        herdr.write_text(FAKE_HERDR)
        herdr.chmod(herdr.stat().st_mode | stat.S_IXUSR)
        support.fake_herdr(self, FAKE_HERDR)
        self.state = self.tmp / "state"
        self.state.mkdir()
        self.wt = self.tmp / "wt"
        self.root = self.tmp / "repo"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "main")
        (self.root / "ravdo.toml").write_text(TOML)
        board = self.root / "ravdo-board-fake"
        board.write_text(FAKE_BOARD)
        board.chmod(board.stat().st_mode | stat.S_IXUSR)
        self.cfg = config.load(self.root)
        env = {
            "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}",
            "FAKE_DIR": str(self.state),
            "FAKE_WT": str(self.wt),
            "FAKE_REPO": str(self.root),
        }
        patcher = patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        # Here every launch is unsandboxed; test_worker_sandbox.py turns the sandbox on.
        self.opted_out = patch.object(worker_sandbox, "mode", return_value="off")
        self.opted_out.start()
        self.addCleanup(patch.stopall)
        settle = patch.object(launcher_herdr, "SETTLE_SECONDS", 0)
        settle.start()
        self.addCleanup(settle.stop)
        for var in (
            "HERDR_WS",
            "AGENT_NAME",
            "FAKE_TRUST_PROMPT",
            "FAKE_START_FAILS",
            "FAKE_START_TRUST",
            "FAKE_PANE",
            "FAKE_WAIT",
            "FAKE_WS_REPO",
            "FAKE_CLOSE_FAILS",
            "FAKE_HERDR_095",
            "FAKE_FOCUS_LINKED",
            "FAKE_CLI_FAILS",
            "FAKE_READS_STDIN",
            "FAKE_TASK_PATH",
            "FAKE_SCREEN",
            "FAKE_LATE_SCREEN",
            "FAKE_AGENTS",
        ):
            os.environ.pop(var, None)

    def sandbox_ready(self, reason):
        """Use the project's own mode, with a preflight that finds `reason` (None: it runs)."""
        if self.opted_out:
            self.opted_out.stop()
            self.opted_out = None
        ready = patch.object(worker_sandbox, "unavailable", return_value=reason)
        ready.start()
        self.addCleanup(ready.stop)

    def calls(self):
        path = self.state / "calls.jsonl"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def run_worker(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = worker.main(self.cfg, list(args))
        return rc, out.getvalue(), err.getvalue()


class LaunchTest(WorkerTestBase):
    def test_non_main_launch_creates_a_real_worktree_and_watch_counts_its_commits(self):
        git(self.root, "symbolic-ref", "HEAD", "refs/heads/trunk")
        git(self.root, "config", "user.name", "t")
        git(self.root, "config", "user.email", "t@example.invalid")  # privacy-ok
        (self.root / ".gitignore").write_text("reports/\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "base")
        self.cfg = config.load(self.root)
        original = launcher_herdr.herdr_json

        def create(*args):
            if args[:2] == ("worktree", "create"):
                git(
                    self.root,
                    "worktree",
                    "add",
                    "-qb",
                    args[args.index("--branch") + 1],
                    str(self.wt),
                    args[args.index("--base") + 1],
                )
            return original(*args)

        with patch.object(launcher_herdr, "herdr_json", side_effect=create):
            rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        git(self.wt, "add", "-A")
        git(self.wt, "commit", "--allow-empty", "-qm", "worker change")
        handoff = self.wt / "reports" / "rv-8-handoff.md"
        handoff.write_text("HANDOFF COMPLETE\n")
        (self.state / "status").write_text("idle gone")
        with patch.object(worker.time, "sleep"):
            rc, out, err = self.run_worker("watch", "rv8", str(self.wt), str(handoff))
        self.assertEqual(rc, 0, err)
        self.assertIn("READY: 1 commits", out)

    def test_non_main_default_and_policy_override(self):
        git(self.root, "symbolic-ref", "HEAD", "refs/heads/trunk")
        for override, expected in (
            ("", "trunk"),
            ('[policy]\nbase_branch = "release"\n', "release"),
        ):
            with self.subTest(base=expected):
                (self.root / "ravdo.toml").write_text(TOML + override)
                self.cfg = config.load(self.root)
                rc, out, err = self.launch()
                self.assertEqual(rc, 0, err)
                create = next(c for c in reversed(self.calls()) if c[:2] == ["worktree", "create"])
                self.assertEqual(create[create.index("--base") + 1], expected)
                self.assertIn(f"claim on {expected}:", out)

    def launch(
        self,
        kind="claude",
        model="sonnet",
        effort="medium",
        refs="ADR-0005",
        notes="Mind the seam.",
    ):
        return self.run_worker("launch", "8", "worker-cmd", kind, model, effort, refs, notes)

    def test_claude_launch_builds_worktree_permissions_agent_and_contract(self):
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        calls = self.calls()
        create = next(c for c in calls if c[:2] == ["worktree", "create"])
        self.assertEqual(
            create[2:],
            [
                "--workspace",
                "w2",
                "--branch",
                "feat/rv-8-worker-cmd",
                "--base",
                "main",
                "--label",
                "rv-8",
            ],
        )  # focused workspace by default
        start = next(c for c in calls if c[:2] == ["agent", "start"])
        self.assertEqual(
            start,
            [
                "agent",
                "start",
                "rv8",
                "--kind",
                "claude",
                "--pane",
                "p1",
                "--",
                "--model",
                "sonnet",
                "--effort",
                "medium",
            ],
        )
        settings = json.loads((self.wt / ".claude" / "settings.local.json").read_text())
        self.assertIn("Bash(.ravdo/ravdo:*)", settings["permissions"]["allow"])
        self.assertIn("Bash(git push:*)", settings["permissions"]["deny"])
        self.assertIn("Bash(gh:*)", settings["permissions"]["deny"])
        for cli in (".ravdo/ravdo", "./.ravdo/ravdo"):  # ask beats the wrapper's allow rule
            self.assertIn(f"Bash({cli} changelog:*)", settings["permissions"]["ask"])
        self.assertTrue((self.wt / "reports").is_dir())
        prompt = next(c for c in calls if c[:2] == ["agent", "prompt"])
        self.assertEqual(prompt[2], "rv8")
        contract = prompt[3]
        for phrase in (
            "RV-8 (Worker launch and watch)",
            "feat/rv-8-worker-cmd",
            "ADR-0005",
            "Mind the seam.",
            str(self.wt / "reports" / "rv-8-handoff.md"),
            ".ravdo/ravdo check",
            "HANDOFF COMPLETE",
            "Deviations",
        ):
            self.assertIn(phrase, contract)
        self.assertNotIn("{", contract)
        self.assertNotIn(
            "do not ask", contract
        )  # the Codex-only extras stay out of a Claude contract
        self.assertIn("launched rv8 (claude sonnet medium) on feat/rv-8-worker-cmd", out)
        self.assertIn(
            f"watch: .ravdo/ravdo worker watch rv8 {self.wt} {self.wt}/reports/rv-8-handoff.md", out
        )
        self.assertIn(
            'task edit RV-8 -s "In Progress"', out
        )  # no task file here: the manual claim line

    def seed_task_file(self, rel="backlog/tasks/rv-8 - worker.md"):
        git(self.root, "config", "user.name", "t")
        git(self.root, "config", "user.email", "t@example.invalid")  # privacy-ok
        target = self.root / rel
        target.parent.mkdir(parents=True)
        target.write_text("task\n")
        os.environ["FAKE_TASK_PATH"] = rel
        (self.root / "other.txt").write_text("a\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "base")

    def head_files(self):
        done = subprocess.run(
            ["git", "-C", str(self.root), "show", "--name-only", "--format=%s", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )
        return done.stdout.split("\n")[0], done.stdout.split("\n")[1:]

    def test_launch_claims_the_task_on_main_and_commits_only_the_task_file(self):
        self.seed_task_file()
        (self.root / "other.txt").write_text("b\n")  # unrelated dirt stays out of the claim
        git(self.root, "add", "other.txt")
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        logged = (self.state / "claims.log").read_text()
        for part in ("edit RV-8", "-s In Progress", "-a @rv8", "sonnet", "medium", "claude"):
            self.assertIn(part, logged)
        subject, files = self.head_files()
        self.assertIn("RV-8", subject)
        self.assertEqual([f for f in files if f], ["backlog/tasks/rv-8 - worker.md"])
        self.assertNotIn("claim on main:", out)
        self.assertIn("claimed RV-8", out)

    def test_claim_finds_the_task_file_from_the_boards_get_path(self):
        self.seed_task_file("work-items/eight.md")  # not where Backlog.md keeps tasks
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        subject, files = self.head_files()
        self.assertIn("RV-8", subject)
        self.assertEqual([f for f in files if f], ["work-items/eight.md"])

    def test_claim_without_a_path_from_the_board_falls_back_to_the_manual_line(self):
        self.seed_task_file()
        del os.environ["FAKE_TASK_PATH"]  # the board's get gives no path
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertIn("claim on main:", out)
        self.assertFalse((self.state / "claims.log").exists())

    def test_claim_runs_the_board_cli_with_stdin_closed(self):
        self.seed_task_file()
        os.environ["FAKE_READS_STDIN"] = "1"
        held_r, held_w = os.pipe()  # an open pipe with no writer activity: a read would block
        saved = os.dup(0)
        os.dup2(held_r, 0)
        try:
            rc, out, err = self.launch()
        finally:
            os.dup2(saved, 0)
            for fd in (saved, held_r, held_w):
                os.close(fd)
        self.assertEqual(rc, 0, err)
        waited = int((self.state / "stdin.log").read_text().split()[1])
        self.assertLess(waited, 2)  # closed stdin gives EOF at once; an open pipe waits out -t 2

    def test_failed_claim_still_launches_and_prints_the_manual_command(self):
        self.seed_task_file()
        os.environ["FAKE_CLI_FAILS"] = "1"
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertIn("claim on main:", out)
        self.assertIn("could not claim", err)
        self.assertEqual(self.head_files()[0], "base")

    def test_claim_is_skipped_when_the_checkout_is_not_on_the_base_branch(self):
        self.seed_task_file()
        git(self.root, "checkout", "-qb", "side")
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertFalse((self.state / "claims.log").exists())
        self.assertIn("claim on main:", out)

    def test_launch_refuses_a_task_with_unanswered_open_questions(self):
        rc, out, err = self.run_worker(
            "launch", "9", "slug", "claude", "sonnet", "medium", "none", "n"
        )
        self.assertEqual(rc, 1, err)
        self.assertIn("RV-9 has unanswered open questions", err)
        self.assertIn("Which provider?", err)
        self.assertNotIn("Name?", err)
        self.assertEqual(self.calls(), [])

    def test_launch_proceeds_when_questions_are_answered_or_deferred(self):
        rc, out, err = self.run_worker(
            "launch", "10", "slug", "claude", "sonnet", "medium", "none", "n"
        )
        self.assertEqual(rc, 0, err)

    def test_launch_of_a_provider_outside_project_agents_is_refused(self):
        (self.root / "ravdo.toml").write_text(
            TOML.replace("[project]\n", '[project]\nagents = ["claude"]\n')
        )
        self.cfg = config.load(self.root)
        rc, out, err = self.launch(kind="codex", model="gpt-x", effort="high")
        self.assertEqual(rc, 2, err)
        self.assertIn("codex is not in [project] agents (claude)", err)
        self.assertEqual(self.calls(), [])

    def test_codex_launch_flags_rules_file_and_extras(self):
        rc, out, err = self.launch(kind="codex", model="gpt-x", effort="high")
        self.assertEqual(rc, 0, err)
        calls = self.calls()
        start = next(c for c in calls if c[:2] == ["agent", "start"])
        self.assertEqual(
            start,
            [
                "agent",
                "start",
                "rv8",
                "--kind",
                "codex",
                "--pane",
                "p1",
                "--",
                "-m",
                "gpt-x",
                "-c",
                "model_reasoning_effort=high",
                "-s",
                "workspace-write",
                "-a",
                "on-request",
            ],
        )
        rules = (self.wt / ".codex" / "rules" / "worker.local.rules").read_text()
        self.assertIn('pattern=["gh"], decision="forbidden"', rules)
        contract = next(c for c in calls if c[:2] == ["agent", "prompt"])[3]
        self.assertIn("You do not read CLAUDE.md", contract)
        self.assertIn("Leave your changes uncommitted", contract)
        self.assertIn("the coordinator reads the diff and commits", contract)
        self.assertNotIn("add and commit are allowed", contract)
        self.assertFalse((self.wt / ".claude").exists())

    def test_codex_rules_forbid_history_rewrites_and_extras_route_them_to_the_coordinator(self):
        rc, out, err = self.launch(kind="codex", model="gpt-x", effort="high")
        self.assertEqual(rc, 0, err)
        rules = (self.wt / ".codex" / "rules" / "worker.local.rules").read_text()
        self.assertIn('["add", "commit", "rebase", "merge"]], decision="forbidden"', rules)
        self.assertIn('"commit"', rules)
        contract = next(c for c in self.calls() if c[:2] == ["agent", "prompt"])[3]
        self.assertIn("coordinator rebases, merges and amends", contract)

    def test_claude_launch_does_not_get_codex_git_text(self):
        self.launch()
        contract = next(c for c in self.calls() if c[:2] == ["agent", "prompt"])[3]
        self.assertNotIn("coordinator rebases", contract)

    def test_codex_start_over_the_hourly_cap_is_refused_naming_the_next_slot(self):
        self.cfg.data["policy"]["codex_starts_per_hour"] = 2
        now = 1_000_000.0
        starts = self.root / "reports" / "codex-starts.json"
        starts.parent.mkdir()
        starts.write_text(json.dumps([now - 3000, now - 600]))
        with patch.object(worker.time, "time", return_value=now):
            rc, out, err = self.launch(kind="codex", model="gpt-x", effort="high")
        self.assertEqual(rc, 1)
        self.assertIn("2 starts per hour", err)
        self.assertIn("next slot opens in 10 min", err)
        self.assertIn("Claude worker", err)
        self.assertFalse(any(c[:2] == ["agent", "start"] for c in self.calls()))

    def test_codex_start_under_the_cap_is_recorded_and_old_starts_expire(self):
        now = 1_000_000.0
        starts = self.root / "reports" / "codex-starts.json"
        starts.parent.mkdir()
        starts.write_text(json.dumps([now - 4000, now - 3700, now - 100]))
        with patch.object(worker.time, "time", return_value=now):
            rc, out, err = self.launch(kind="codex", model="gpt-x", effort="high")
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(starts.read_text()), [now - 100, now])

    def test_codex_starts_from_a_linked_worktree_count_with_the_main_checkout(self):
        git(
            self.root,
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@t",
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "i",
        )
        linked = self.tmp / "linked"
        git(self.root, "worktree", "add", "-q", "-b", "side", str(linked))
        (linked / "ravdo.toml").write_text(TOML)
        other = config.load(linked)
        now = 1_000_000.0
        with patch.object(worker.time, "time", return_value=now):
            worker.record_codex_start(other)
            worker.record_codex_start(self.cfg)
            self.assertEqual(worker.recent_codex_starts(other), [now, now])
            self.assertEqual(worker.recent_codex_starts(self.cfg), [now, now])
        self.assertFalse((linked / "reports" / "codex-starts.json").exists())

    def test_claude_launches_ignore_the_cap_and_a_zero_cap_disables_it(self):
        self.cfg.data["policy"]["codex_starts_per_hour"] = 0
        for _ in range(2):
            rc, out, err = self.launch(kind="codex", model="gpt-x", effort="high")
            self.assertEqual(rc, 0, err)

    def test_env_overrides_workspace_and_agent_name(self):
        os.environ["HERDR_WS"] = "w1"
        os.environ["AGENT_NAME"] = "rv8-b"
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        calls = self.calls()
        self.assertIn(["workspace", "list"], calls)  # explicit workspaces are checked too
        self.assertIn("w1", next(c for c in calls if c[:2] == ["worktree", "create"]))
        self.assertEqual(next(c for c in calls if c[:2] == ["agent", "start"])[2], "rv8-b")
        self.assertIn("worker watch rv8-b", out)

    def test_repo_mismatch_refuses_before_creating_a_worktree(self):
        other = self.tmp / "other-repo"
        other.mkdir()
        git(other, "init", "-q", "-b", "main")
        os.environ["FAKE_WS_REPO"] = str(other)
        for ws in (None, "w1"):
            with self.subTest(workspace=ws):
                if ws:
                    os.environ["HERDR_WS"] = ws
                rc, out, err = self.launch()
                self.assertEqual(rc, 1)
                self.assertIn(str(other), err)
                self.assertIn(str(self.root), err)
                self.assertIn("--allow-repo-mismatch", err)
                self.assertNotIn("launched", out)
                self.assertFalse(any(c[:2] == ["worktree", "create"] for c in self.calls()))

    def test_herdr_095_repo_root_comes_from_worktree_list(self):
        os.environ["FAKE_HERDR_095"] = "1"
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertIn(["worktree", "list", "--workspace", "w2"], self.calls())
        other = self.tmp / "other-repo"
        other.mkdir()
        git(other, "init", "-q", "-b", "main")
        os.environ["FAKE_WS_REPO"] = str(other)
        rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn("--allow-repo-mismatch", err)

    def test_focus_on_a_worker_workspace_launches_from_the_main_workspace(self):
        os.environ["FAKE_HERDR_095"] = "1"
        os.environ["FAKE_FOCUS_LINKED"] = "1"  # focus sits on w2, a worker of main workspace w1
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        create = next(c for c in self.calls() if c[:2] == ["worktree", "create"])
        self.assertEqual(create[create.index("--workspace") + 1], "w1")
        self.assertIn("launched", out)

    def test_explicit_workspace_is_never_retargeted(self):
        os.environ["FAKE_HERDR_095"] = "1"
        os.environ["FAKE_FOCUS_LINKED"] = "1"
        os.environ["HERDR_WS"] = "w2"
        rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn("linked_worktree_source", err)
        creates = [c for c in self.calls() if c[:2] == ["worktree", "create"]]
        self.assertEqual([c[c.index("--workspace") + 1] for c in creates], ["w2"])

    def test_explicit_override_allows_a_different_repo(self):
        other = self.tmp / "other-repo"
        other.mkdir()
        git(other, "init", "-q", "-b", "main")
        os.environ["FAKE_WS_REPO"] = str(other)
        rc, out, err = self.run_worker(
            "launch",
            "--allow-repo-mismatch",
            "8",
            "worker-cmd",
            "claude",
            "sonnet",
            "medium",
            "",
            "",
        )
        self.assertEqual(rc, 0, err)
        self.assertIn("launched", out)

    def test_linked_project_worktree_matches_its_main_repo(self):
        git(
            self.root,
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.invalid",  # privacy-ok
            "commit",
            "--allow-empty",
            "-qm",
            "base",
        )
        linked = self.tmp / "linked"
        git(self.root, "worktree", "add", "-qb", "linked", str(linked))
        (linked / "ravdo.toml").write_text(TOML)
        board = linked / "ravdo-board-fake"
        board.write_text(FAKE_BOARD)
        board.chmod(0o755)
        self.cfg = config.load(linked)
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)

    def test_unknown_workspace_refuses_before_creating_a_worktree(self):
        os.environ["HERDR_WS"] = "missing"
        rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn("missing", err)
        self.assertFalse(any(c[:2] == ["worktree", "create"] for c in self.calls()))

    def test_not_ready_stops_without_answering_the_prompt(self):
        for kind, model, trigger in (
            ("claude", "sonnet", "FAKE_START_TRUST"),
            ("claude", "sonnet", "FAKE_TRUST_PROMPT"),
            ("codex", "gpt-x", "FAKE_START_TRUST"),
            ("codex", "gpt-x", "FAKE_TRUST_PROMPT"),
        ):
            with self.subTest(kind=kind, trigger=trigger):
                (self.state / "calls.jsonl").unlink(missing_ok=True)
                with patch.dict(os.environ, {trigger: "1"}):
                    rc, out, err = self.launch(kind=kind, model=model)
                self.assertEqual(rc, 1)
                self.assertNotIn("launched", out)
                self.assertIn("not ready", err)
                self.assertIn(str(self.wt), err)
                self.assertIn(kind, err)
                self.assertIn("trust", err)
                calls = self.calls()
                self.assertIn(["pane", "close", "p1"], calls)
                self.assertFalse(any(c[:2] == ["agent", "send-keys"] for c in calls))
                self.assertFalse(any(c[:2] == ["agent", "wait"] for c in calls))
                self.assertEqual(
                    sum(c[:2] == ["agent", "prompt"] for c in calls),
                    int(trigger == "FAKE_TRUST_PROMPT"),
                )

    def test_cleanup_failure_tells_the_human_which_pane_to_close(self):
        os.environ.update(FAKE_START_TRUST="1", FAKE_CLOSE_FAILS="1")
        rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn("herdr pane close p1", err)
        self.assertIn("close failed", err)
        self.assertNotIn("launched", out)

    def test_bad_arguments_fail_before_touching_herdr(self):
        for args, message in (
            (("launch", "8", "s", "claude", "sonnet", "medium", "refs"), "usage"),
            (("launch", "8", "s", "gemini", "sonnet", "medium", "r", "n"), "claude or codex"),
            (("launch", "8", "s", "claude", "mystery", "medium", "r", "n"), "models.allowed"),
            (("launch", "8", "s", "claude", "sonnet", "", "r", "n"), "effort"),
            (("launch", "x", "s", "claude", "sonnet", "medium", "r", "n"), "task number"),
            (("launch", "99", "s", "claude", "sonnet", "medium", "r", "n"), "not found"),
            (("frobnicate",), "usage"),
        ):
            rc, out, err = self.run_worker(*args)
            self.assertNotEqual(rc, 0, args)
            self.assertIn(message, err, args)
        self.assertEqual(self.calls(), [])

    def test_agent_start_failure_is_reported(self):
        os.environ["FAKE_START_FAILS"] = "1"
        rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn("agent start failed", err)
        self.assertFalse(any(c[:2] == ["agent", "prompt"] for c in self.calls()))

    def test_unsupported_model_in_the_pane_fails_the_launch_with_the_agents_message(self):
        sol = "The 'sol' model is not supported when using Codex with a ChatGPT account"
        for pane, message in (
            (f"banner\n■ {sol}\n", sol),
            (
                "error: unexpected argument '-m' found\nUsage: codex",
                "error: unexpected argument '-m' found",
            ),
        ):
            with self.subTest(message=message):
                os.environ["FAKE_PANE"] = pane
                rc, out, err = self.launch(kind="codex", model="gpt-x", effort="high")
                self.assertEqual(rc, 1)
                self.assertNotIn("launched", out)
                self.assertIn(message, err)
                self.assertIn("rejected", err)
                self.assertTrue(any(c[:2] == ["agent", "prompt"] for c in self.calls()))

    def test_healthy_pane_after_the_contract_still_launches(self):
        os.environ["FAKE_PANE"] = "Working on the task..."
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)

    def test_launch_waits_for_the_agent_to_leave_idle_and_sends_no_key_when_it_did(self):
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        calls = self.calls()
        wait = next(c for c in calls if c[:2] == ["agent", "wait"])
        self.assertEqual(wait[2], "rv8")
        for state in ("working", "blocked", "done"):
            self.assertIn(state, wait)
        self.assertNotIn("idle", wait)
        self.assertFalse(any(c[:2] == ["agent", "send-keys"] for c in calls))

    def test_launch_resends_enter_once_when_the_contract_sat_unsent(self):
        os.environ["FAKE_WAIT"] = "after_key"
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        keys = [c for c in self.calls() if c[:2] == ["agent", "send-keys"]]
        self.assertEqual(keys, [["agent", "send-keys", "rv8", "enter"]])
        self.assertEqual(len([c for c in self.calls() if c[:2] == ["agent", "wait"]]), 2)
        self.assertIn("launched", out)

    def test_launch_reports_agent_not_ready_when_enter_does_not_start_a_turn(self):
        os.environ["FAKE_WAIT"] = "never"
        rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertNotIn("launched", out)
        self.assertIn("agent_not_ready", err)
        self.assertIn(str(self.wt), err)
        calls = self.calls()
        self.assertEqual(len([c for c in calls if c[:2] == ["agent", "send-keys"]]), 1)
        self.assertEqual(len([c for c in calls if c[:2] == ["agent", "wait"]]), 2)
        self.assertFalse(any(c[:2] == ["pane", "close"] for c in calls))  # contract stays visible

    def test_a_rejected_launch_reports_the_rejection_before_any_submit_check(self):
        os.environ["FAKE_PANE"] = "error: unexpected argument '-m' found"
        os.environ["FAKE_WAIT"] = "never"
        rc, out, err = self.launch(kind="codex", model="gpt-x", effort="high")
        self.assertEqual(rc, 1)
        self.assertIn("rejected", err)
        self.assertFalse(
            any(c[:2] in (["agent", "wait"], ["agent", "send-keys"]) for c in self.calls())
        )

    def test_failed_startup_read_is_not_reported_as_success(self):
        with patch.dict(os.environ, {"FAKE_READ_FAILS": "1"}):
            rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertNotIn("launched", out)
        self.assertIn("pane unavailable", err)

    def test_worker_runs_through_the_dispatch_table(self):
        self.assertIn("worker", dispatch.BUILTINS)
        (self.root / "override.sh").write_text("#!/bin/sh\necho overridden\n")
        (self.root / "override.sh").chmod(0o755)
        (self.root / "ravdo.toml").write_text(
            TOML + '[commands.override]\nworker = "override.sh"\n'
        )
        cfg = config.load(self.root)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            # The override's stdout bypasses redirect_stdout, so check the exit code only.
            rc = dispatch.dispatch("worker", ["launch"], cfg)
        self.assertEqual(rc, 0)
        self.assertEqual(self.calls(), [])  # the built-in never ran


# Synthetic screen; the option texts are the ones Codex's blocking start dialog uses.
UPDATE_SCREEN = """  Update available! 1.0.0 -> 1.1.0

> 1. Update now (runs `synthetic install`)
  2. Skip
  3. Skip until next version

  Press enter to continue
"""
BANNER_SCREEN = "Update available! 1.0.0 -> 1.1.0\nSee full release notes:\n> "


class UpdatePromptTest(WorkerTestBase):
    def launch_codex(self):
        return self.run_worker(
            "launch", "8", "s", "codex", "gpt-x", "high", "ADR-0005", "Two words"
        )

    def test_update_prompt_is_named_and_gets_no_input(self):
        for trigger, prompts in (
            ("FAKE_START_TRUST", 0),  # herdr reports agent_not_ready at start
            ("FAKE_TRUST_PROMPT", 1),  # or when the contract is submitted
            (None, 0),  # or calls the agent ready
        ):
            with self.subTest(trigger=trigger):
                (self.state / "calls.jsonl").unlink(missing_ok=True)
                env = {"FAKE_SCREEN": UPDATE_SCREEN}
                if trigger == "FAKE_START_TRUST":
                    env[trigger] = "1"
                if trigger == "FAKE_TRUST_PROMPT":  # the screen appears with the submission
                    env = {"FAKE_LATE_SCREEN": UPDATE_SCREEN, trigger: "1"}
                with patch.dict(os.environ, env):
                    rc, out, err = self.launch_codex()
                self.assertEqual(rc, 1)
                self.assertNotIn("launched", out)
                self.assertIn("startup update prompt", err)
                self.assertNotIn("folder-trust", err)
                self.assertIn("worker resume 8 codex gpt-x high ADR-0005 'Two words'", err)
                calls = self.calls()
                self.assertEqual(sum(c[:2] == ["agent", "prompt"] for c in calls), prompts)
                self.assertFalse(any(c[:2] == ["agent", "send-keys"] for c in calls))
                self.assertNotIn(["pane", "close", "p1"], calls)  # the human answers there

    def test_update_prompt_that_appears_late_never_gets_enter(self):
        os.environ.update(FAKE_WAIT="never", FAKE_LATE_SCREEN=UPDATE_SCREEN)
        rc, out, err = self.launch_codex()
        self.assertEqual(rc, 1)
        self.assertIn("startup update prompt", err)
        self.assertFalse(any(c[:2] == ["agent", "send-keys"] for c in self.calls()))

    def test_passive_update_banner_is_not_a_prompt(self):
        os.environ["FAKE_SCREEN"] = BANNER_SCREEN
        rc, out, err = self.launch_codex()
        self.assertEqual(rc, 0, err)
        os.environ["FAKE_START_TRUST"] = "1"
        rc, out, err = self.launch_codex()
        self.assertEqual(rc, 1)
        self.assertIn("folder-trust prompt", err)
        self.assertIn("worker resume", err)


class ResumeTest(WorkerTestBase):
    """`worker resume`: the contract to a running agent in the retained worktree, then the claim."""

    def setUp(self):
        super().setUp()
        git(self.root, "config", "user.name", "t")
        git(self.root, "config", "user.email", "t@example.invalid")  # privacy-ok
        (self.root / ".gitignore").write_text("reports/\n")
        (self.root / "task.md").write_text("synthetic task\n")
        os.environ["FAKE_TASK_PATH"] = "task.md"
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "base")
        git(self.root, "worktree", "add", "-qb", "feat/rv-8-slice", str(self.wt))
        for item in worker.permission_files("codex"):
            (self.wt / item["path"]).parent.mkdir(parents=True, exist_ok=True)
            (self.wt / item["path"]).write_text(item["content"])

    def agent(self, **over):
        agent = {"agent": "codex", "agent_status": "idle", "pane_id": "p9"}
        return agent | {"cwd": str(self.wt), "foreground_cwd": str(self.wt)} | over

    def resume(self, *agents, num="8"):
        os.environ["FAKE_AGENTS"] = json.dumps(list(agents))
        return self.run_worker("resume", num, "codex", "gpt-x", "high", "ADR-0005", "Note.")

    def sent(self):
        return [c for c in self.calls() if c[:2] == ["agent", "prompt"]]

    def test_resume_names_the_agent_sends_the_contract_and_claims(self):
        elsewhere = self.agent(cwd=str(self.root), foreground_cwd=str(self.root), pane_id="p2")
        rc, out, err = self.resume(elsewhere, self.agent())
        self.assertEqual(rc, 0, err)
        calls = self.calls()
        self.assertIn(["agent", "rename", "p9", "rv8"], calls)
        contract = worker.render_contract(
            self.cfg,
            "RV-8",
            "feat/rv-8-slice",
            self.wt / "reports/rv-8-handoff.md",
            "Worker launch and watch",
            "ADR-0005",
            "Note.",
            "codex",
        )
        self.assertEqual(self.sent(), [["agent", "prompt", "rv8", contract]])
        self.assertIn("edit RV-8 -s In Progress -a @rv8", (self.state / "claims.log").read_text())
        self.assertIn("claimed RV-8 on main for @rv8", out)
        self.assertEqual(len(worker.recent_codex_starts(self.cfg)), 1)
        self.assertIn(f"worker watch rv8 {self.wt}", out)
        for verb in (["worktree", "create"], ["agent", "start"], ["agent", "send-keys"]):
            self.assertFalse(any(c[:2] == verb for c in calls), verb)

    def test_resume_refuses_without_sending_or_closing_anything(self):
        for agents, message in (
            ((), "codex -m gpt-x"),  # no agent: the start command, with the launch flags
            ((self.agent(agent="claude"),), "no running codex agent"),
            ((self.agent(), self.agent(pane_id="p10")), "2 codex agents"),
            ((self.agent(agent_status="working"),), "working"),
            ((self.agent(agent_status="blocked"),), "blocked"),
        ):
            with self.subTest(message=message):
                rc, out, err = self.resume(*agents)
                self.assertEqual(rc, 1)
                self.assertIn(message, err)
        rc, out, err = self.resume(self.agent(), num="10")
        self.assertIn("no worktree", err)
        os.environ["FAKE_SCREEN"] = UPDATE_SCREEN
        rc, out, err = self.resume(self.agent(agent_status="blocked"))
        self.assertIn("startup update prompt", err)
        del os.environ["FAKE_SCREEN"]
        (self.wt / ".codex/rules/worker.local.rules").unlink()
        rc, out, err = self.resume(self.agent())
        self.assertIn("worker.local.rules", err)
        self.assertEqual(self.sent(), [])
        calls = self.calls()
        for verb in (["pane", "close"], ["agent", "send-keys"], ["agent", "rename"]):
            self.assertFalse(any(c[:2] == verb for c in calls), verb)
        self.assertFalse((self.state / "claims.log").exists())

    def test_resume_refuses_a_claimed_task(self):
        claimed = {"title": "Worker launch and watch", "status": "In Progress"}
        with patch.object(worker, "fetch_task", return_value=claimed):
            rc, out, err = self.resume(self.agent())
        self.assertEqual(rc, 1)
        self.assertIn("In Progress", err)
        self.assertEqual(self.calls(), [])

    def test_resume_reports_a_refused_prompt_and_leaves_the_pane(self):
        os.environ["FAKE_TRUST_PROMPT"] = "1"
        rc, out, err = self.resume(self.agent(name="rv8"))
        self.assertEqual(rc, 1)
        self.assertIn("agent_not_ready", err)
        self.assertFalse(any(c[:2] == ["pane", "close"] for c in self.calls()))
        self.assertFalse((self.state / "claims.log").exists())

    def test_resume_works_with_a_bring_your_own_launcher_that_lists_the_verb(self):
        exe = self.root / "byo"
        exe.write_text("""#!/usr/bin/env python3
import json, os, sys
req = json.load(sys.stdin)
if sys.argv[1] == "capabilities":
    verbs = ["capabilities", "launch"] + os.environ["BYO_VERBS"].split()
    print(json.dumps({"protocol": 1, "name": "byo", "verbs": verbs}))
else:
    with open(os.environ["FAKE_DIR"] + "/request.json", "w") as fh:
        json.dump([sys.argv[1:], req], fh)
    print('{"resumed": true}')
""")
        exe.chmod(0o755)
        self.cfg.data["worker"] = {"launcher": "./byo"}
        request = self.state / "request.json"
        with patch.dict(os.environ, {"BYO_VERBS": ""}):
            rc, out, err = self.resume(self.agent())
        self.assertEqual(rc, 1)
        self.assertIn("launcher ./byo does not list `resume`", err)
        self.assertFalse(request.exists())
        with patch.dict(os.environ, {"BYO_VERBS": "resume"}):
            rc, out, err = self.resume(self.agent())
        self.assertEqual(rc, 0, err)
        verb, req = json.loads(request.read_text())
        self.assertEqual(verb, ["resume"])
        self.assertEqual((req["worker"], req["worktree"]), ("rv8", str(self.wt)))
        self.assertEqual(req["agent_args"], worker.agent_args("codex", "gpt-x", "high"))
        self.assertIn("Worker launch and watch", req["contract"])
        self.assertIn("claimed RV-8 on main for @rv8", out)
        self.assertEqual(self.calls(), [])  # nothing went to Herdr

    def test_read_and_send_reach_the_herdr_pane(self):
        rc, out, err = self.run_worker("read", "RV-8")
        self.assertEqual((rc, out), (0, "Do you trust the files in this folder?\n"), err)
        rc, out, err = self.run_worker("send", "RV-8", "Fix the test")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.sent(), [["agent", "prompt", "rv8", "Fix the test"]])
        self.assertIn(f"worker watch rv8 {self.wt}", out)
        self.assertFalse(any(c[:2] == ["agent", "send-keys"] for c in self.calls()))


class WatchTest(WorkerTestBase):
    def setUp(self):
        super().setUp()
        self.wt.mkdir()
        git(self.wt, "init", "-q", "-b", "main")
        git(self.wt, "config", "user.email", "t@example.invalid")  # privacy-ok
        git(self.wt, "config", "user.name", "t")
        (self.wt / ".gitignore").write_text("reports/\n")
        (self.wt / "a.txt").write_text("a")
        git(self.wt, "add", "-A")
        git(self.wt, "commit", "-q", "-m", "base")
        git(self.wt, "checkout", "-q", "-b", "feat/rv-8-x")
        (self.wt / "reports").mkdir()
        self.handoff = self.wt / "reports" / "rv-8-handoff.md"

    def commit(self, name="b.txt"):
        (self.wt / name).write_text("b")
        git(self.wt, "add", "-A")
        git(self.wt, "commit", "-q", "-m", name)

    def status(self, *states):
        (self.state / "status").write_text(" ".join(states))

    def watch(self, *extra, idle_polls=40):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = worker.watch(
                self.cfg, "rv8", self.wt, self.handoff, *extra, interval=0, idle_polls=idle_polls
            )
        return rc, out.getvalue().splitlines()

    def test_ready_needs_idle_final_line_commits_and_a_clean_tree(self):
        self.status("working", "idle")
        self.commit()
        self.handoff.write_text("notes\nHANDOFF COMPLETE\n")
        rc, lines = self.watch()
        self.assertEqual((rc, lines), (0, ["READY: 1 commits"]))

    def test_watch_command_uses_the_launch_base_instead_of_telemetry(self):
        git(self.wt, "branch", "-m", "main", "trunk")
        git(self.wt, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
        for override in ("", '[policy]\nbase_branch = "trunk"\n'):
            with self.subTest(override=override):
                (self.root / "ravdo.toml").write_text(TOML + override)
                self.cfg = config.load(self.root)
                with patch.object(worker, "watch", return_value=0) as watch:
                    rc, out, err = self.run_worker("watch", "rv8", str(self.wt), str(self.handoff))
                self.assertEqual(rc, 0, err)
                self.assertEqual(watch.call_args.kwargs["base"], "trunk")

    def test_blocked_is_said_once_per_stretch_then_ready(self):
        self.commit()
        self.handoff.write_text("HANDOFF COMPLETE\n")
        self.status("blocked", "blocked", "working", "idle")
        rc, lines = self.watch()
        self.assertEqual(rc, 0)
        self.assertEqual(
            lines, ["BLOCKED: needs approval (herdr agent read rv8)", "READY: 1 commits"]
        )

    def test_dirty_worktree_over_a_finished_handoff_is_flagged_once(self):
        self.commit()
        self.handoff.write_text("HANDOFF COMPLETE\n")
        (self.wt / "stray.txt").write_text("x")
        self.status("idle", "idle", "idle")
        rc, lines = self.watch()  # then the agent disappears
        self.assertEqual(rc, 1)
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].startswith("HANDOFF COMPLETE but worktree dirty: ?? stray.txt"))
        self.assertEqual(lines[1], "agent gone")

    def codex_worktree(self):
        """What launch leaves in a Codex worktree: the rules file, ignored by `*.local.*`."""
        (self.wt / ".gitignore").write_text("reports/\n*.local.*\n")
        git(self.wt, "commit", "-q", "-am", "ignore local files")
        git(self.wt, "branch", "-f", "main")
        rules = self.wt / ".codex" / "rules" / "worker.local.rules"
        rules.parent.mkdir(parents=True)
        rules.write_text("")

    def test_codex_finished_and_uncommitted_is_done_awaiting_commit(self):
        self.codex_worktree()  # no commit: a Codex worker cannot make one
        self.handoff.write_text("HANDOFF COMPLETE\n")
        (self.wt / "b.txt").write_text("work")
        self.status("working", "idle", "idle")
        rc, lines = self.watch(idle_polls=2)
        self.assertEqual((rc, lines), (0, ["DONE, awaiting your commit: ?? b.txt"]))

    def test_codex_correction_round_waits_for_the_phrase(self):
        self.codex_worktree()
        self.commit("one.txt")  # the coordinator's commit of the first round
        self.handoff.write_text("old\nHANDOFF COMPLETE\n")
        (self.wt / "two.txt").write_text("fix")
        self.status("idle")
        rc, lines = self.watch("1", "Review fixes")
        self.assertEqual((rc, lines), (1, ["agent gone"]))
        self.handoff.write_text("Review fixes\nHANDOFF COMPLETE\n")
        self.status("idle")
        rc, lines = self.watch("1", "Review fixes")
        self.assertEqual((rc, lines), (0, ["DONE, awaiting your commit: ?? two.txt"]))

    def test_claude_dirty_worktree_without_commits_is_not_done(self):
        self.handoff.write_text("HANDOFF COMPLETE\n")
        (self.wt / "b.txt").write_text("work")
        self.status("idle", "idle")
        rc, lines = self.watch()
        self.assertEqual((rc, lines), (1, ["agent gone"]))

    def test_codex_aws_placeholder_is_not_dirt(self):
        self.commit()
        self.handoff.write_text("HANDOFF COMPLETE\n")
        (self.wt / ".aws").mkdir()
        self.status("idle")
        rc, lines = self.watch()
        self.assertEqual((rc, lines), (0, ["READY: 1 commits"]))

    def test_correction_round_waits_for_more_commits_and_the_phrase(self):
        self.commit("one.txt")
        self.handoff.write_text("old\nHANDOFF COMPLETE\n")
        self.status("idle", "idle", "idle")
        rc, lines = self.watch(
            "1", "Review fixes"
        )  # one commit already seen; the phrase is missing
        self.assertEqual((rc, lines), (1, ["agent gone"]))
        self.commit("two.txt")
        self.status("idle", "idle", "idle")
        rc, lines = self.watch("1", "Review fixes")  # a new commit but still no phrase
        self.assertEqual((rc, lines), (1, ["agent gone"]))
        self.handoff.write_text("Review fixes\nHANDOFF COMPLETE\n")
        self.status("idle")
        rc, lines = self.watch("1", "Review fixes")
        self.assertEqual((rc, lines), (0, ["READY: 2 commits"]))

    def test_handoff_must_end_with_the_final_line(self):
        self.commit()
        self.handoff.write_text("HANDOFF COMPLETE\nmore text\n")
        self.status("idle", "idle")
        rc, lines = self.watch()
        self.assertEqual((rc, lines), (1, ["agent gone"]))

    def test_idle_without_a_handoff_speaks_once(self):
        self.commit()
        self.status(*(["idle"] * 6))
        rc, lines = self.watch(idle_polls=3)
        self.assertEqual(rc, 1)
        self.assertEqual(lines, ["IDLE ~10 min without handoff (commits=1)", "agent gone"])

    def test_events_in_order_for_a_whole_run(self):
        self.status("working", "blocked", "working", "idle", "idle")
        self.handoff.write_text("working\n")

        def finish():
            self.commit()
            self.handoff.write_text("HANDOFF COMPLETE\n")

        real_sleep = worker.time.sleep
        calls = []

        def sleep(seconds):
            calls.append(seconds)
            if len(calls) == 3:
                finish()
            real_sleep(0)

        with patch.object(worker.time, "sleep", sleep):
            rc, lines = self.watch()
        self.assertEqual(rc, 0)
        self.assertEqual(
            lines, ["BLOCKED: needs approval (herdr agent read rv8)", "READY: 1 commits"]
        )


class ContractTest(unittest.TestCase):
    def test_template_comes_from_the_worker_contract_doc(self):
        body = worker.contract_template()
        self.assertIn("{handoff}", body)
        self.assertIn("HANDOFF COMPLETE", body)
        self.assertNotIn("```", body)

    def test_the_shipped_codex_rules_hold_no_allow_or_prompt_rule(self):
        # RV-340: only `forbidden` rules; an allow or prompt rule runs outside the sandbox.
        rules = (worker.FILES / "codex-worker.rules").read_text()
        code = [ln for ln in rules.splitlines() if not ln.lstrip().startswith("#")]
        self.assertTrue(any("forbidden" in ln for ln in code))
        for decision in ("allow", "prompt"):
            self.assertFalse(any(f'decision="{decision}"' in ln for ln in code), decision)

    def test_worker_files_ship_with_the_framework(self):
        for name in ("claude-settings.json", "codex-worker.rules"):
            self.assertTrue((worker.FILES / name).is_file(), name)


def claude_rule_matches(rule: str, command: str) -> bool:
    """Claude Code's `Bash(<pattern>)`: `*` matches any text, so one can stand mid-command.
    This models one command on one line, not how Claude Code splits a longer line."""
    body = rule.removeprefix("Bash(").removesuffix(")")
    return re.fullmatch(".*".join(re.escape(p) for p in body.split("*")), command) is not None


def plain_chain_commands(line: str) -> list[str]:
    """What the rules see of a `;` chain with quoted heredocs, as Claude Code 2.1.353 did live
    (RV-317): each command on its own, without the heredoc body. Other shapes are not modeled."""
    bare = re.sub(r"<<'(\w+)'\n.*?^\1$", "", line, flags=re.DOTALL | re.MULTILINE)
    return [part.strip() for part in bare.split(";")]


class ClaudeSettingsGitTest(unittest.TestCase):
    """RV-283: the shipped settings allow `git commit:*`, so the options the approve policy
    escalates only prompt where an `ask` rule says so (ask beats allow in Claude Code)."""

    RISKY = (
        "git commit -m x --amend",
        "git commit --amend -m x",
        "git commit --amen --no-edit",
        "git commit --am -m x",
        "git commit '--amend' -m x",
        "git commit -m x --edit",
        "git commit --no-verify -m x",
        "git commit -m x --no-verif",
        "git commit --no-veri -m x",
        "git commit --reedit-message=HEAD",
        "git commit --template=t -m x",
        "git commit --interactive",
        "git commit --patch",
        "git commit --gpg-sign -m x",
        "git commit --trailer x=y -m x",
        "git commit --verbose",
        "git commit --fixup=amend:HEAD",
        "git commit --fixup=reword:HEAD",
        "git add --force x",
        "git add --edit",
        "git add --interactive",
        "git add --patch",
        "git diff --output=x",
        "git log --output=x",
        "git show --output=x",
        "git diff --ext-diff",
        "git log --textconv",
        "git show --textconv x",
        "git commit -ae -m x",
        "git commit -e -m x",
        "git commit -m x -n",
        "git commit -n -m x",
        "git commit -an -m x",
        "git commit -am x -p",
        "git commit -S -m x",
        "git commit -ac HEAD",
        "git commit -aie -m x",
        "git commit -m x -qsan",
        "git add -nvf x",
        "git add x -Avp",
        "git status -v",
        "git status --verbose",
        "git status --short -v",
        "git status -sv",
        "git status -sbv",
        "git add -f x",
        "git add x -f",
        "git add -Af x",
        "git add -fv x",
        "git add -e",
        "git add -p",
        "git add -i",
        "git commit",
        "git commit -a",
        "git commit --all",
    )

    def setUp(self):
        text = (worker.FILES / "claude-settings.json").read_text(encoding="utf-8")
        self.perms = json.loads(text)["permissions"]

    def asks(self, command):
        return any(claude_rule_matches(r, command) for r in self.perms["ask"])

    def test_the_commands_are_allowed_so_the_ask_rules_decide(self):
        for rule in ("Bash(git add:*)", "Bash(git commit:*)", "Bash(git diff:*)"):
            self.assertIn(rule, self.perms["allow"])

    def test_a_git_option_the_policy_escalates_prompts(self):
        for command in self.RISKY:
            self.assertTrue(self.asks(command), command)

    def test_the_options_the_policy_allows_do_not_prompt(self):
        for command in (
            "git commit -m x",
            "git commit -am 'fix the thing'",
            "git commit --verify -m x",
            "git commit --no-verbose -m x",
            "git commit --fixup=HEAD",
            "git add x",
            "git add -A",
            "git status --short",
            "git status",
            "git status -sb",
            "git status -sbz",
            "git status -uno",
            "git status --no-verbose",
            "git add -Av x",
            "git add -nvA x",
            "git diff --stat",
            "git diff HEAD~1",
            "git log --oneline -5",
            "git log -p",
            "git show HEAD",
            "git add src/a-f.py",
            "git add src/a-e.py src/b-p.py",
            "git add -n x",
            "git add -nv x",
            "git commit -am x",
            "git commit -mfix",
            "git commit -m x --no-edit",
            "git commit -qm x",
            "git commit -a -m x",
            "git commit --all -m x",
        ):
            self.assertFalse(self.asks(command), command)

    def test_a_risky_letter_after_two_flag_letters_prompts(self):
        # `h` only prints the usage, so clusters with it are not listed.
        for command, (risky, flags, _) in approvals.GIT_SHORT.items():
            for head in itertools.product(flags.replace("h", ""), repeat=2):
                for letter in risky:
                    word = f"-{''.join(head)}{letter}"
                    for line in (f"git {command} {word}", f"git {command} x {word}"):
                        self.assertTrue(self.asks(line), line)

    def test_two_commit_flag_letters_prompt_even_before_a_message(self):
        # The price of holding any longer cluster: `worker approve` allows these.
        cfg = config.Config(Path("/x"), {})
        for command in ("git commit -qam x", "git commit -asm x"):
            self.assertTrue(self.asks(command), command)
            got = approvals.classify(cfg, command, "/x/wt")
            self.assertNotEqual(got["verdict"], "escalate", command)

    def test_heredoc_text_after_a_commit_is_not_read_as_a_commit_option(self):
        heredoc = "cat > reports/h.md <<'EOF'\nuse -p and --force here\nEOF"
        for first, asked in (("git commit -m x", False), ("git commit -p", True)):
            commands = plain_chain_commands(f"{first}; {heredoc}")
            self.assertEqual(any(map(self.asks, commands)), asked, first)

    def test_no_ask_rule_for_a_redirect_target(self):
        # RV-299: Claude Code itself holds a `>&` target with a `$`.
        for rule in self.perms["ask"]:
            self.assertNotIn(">&", rule)

    def test_every_listed_line_also_escalates_under_the_approve_policy(self):
        cfg = config.Config(Path("/x"), {})
        for command in self.RISKY:
            got = approvals.classify(cfg, command, "/x/wt")
            self.assertEqual(got["verdict"], "escalate", command)

    def test_the_ask_rules_keep_the_changelog_ones_and_deny_nothing_new(self):
        for cli in (".ravdo/ravdo", "./.ravdo/ravdo"):
            self.assertIn(f"Bash({cli} changelog:*)", self.perms["ask"])
        self.assertEqual(len(self.perms["deny"]), 7)


@unittest.skipUnless(shutil.which("codex"), "Codex execpolicy is not installed")
class CodexExecpolicyTest(unittest.TestCase):
    def decision(self, *command):
        done = subprocess.run(
            [
                "codex",
                "execpolicy",
                "check",
                "--rules",
                str(worker.FILES / "codex-worker.rules"),
                "--",
                *command,
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return json.loads(done.stdout).get("decision")  # Absent when no rule matches.

    def test_nothing_that_runs_worktree_code_is_allowed(self):
        # RV-340: an allow rule runs the command outside the sandbox. The wrapper and the
        # hooks of `git commit` run code the worktree holds, so no rule may allow them.
        for command in (
            (".ravdo/ravdo", "test", "--full"),
            ("./.ravdo/ravdo", "check", "--jobs", "4"),
            (".ravdo/ravdo", "changelog", "accept", "1.2.0"),
            ("git", "commit", "-m", "x"),
            ("git", "commit", "--no-verify", "-m", "x"),
            ("git", "status"),
        ):
            with self.subTest(command=command):
                self.assertNotEqual(self.decision(*command), "allow")

    def test_the_wrapper_matches_no_rule_so_it_runs_inside_the_sandbox(self):
        for args in (
            ("test", "--full"),
            ("check", "--jobs", "4"),
            ("changelog", "accept", "1.0.0"),
        ):
            with self.subTest(args=args):
                self.assertIsNone(self.decision(".ravdo/ravdo", *args))

    def test_commits_and_staging_are_the_coordinators(self):
        for args in (("commit", "-m", "x"), ("commit", "--amend"), ("add", "-A"), ("rebase", "x")):
            with self.subTest(args=args):
                self.assertEqual(self.decision("git", *args), "forbidden")

    def test_network_and_remote_commands_stay_forbidden(self):
        for command in (("git", "push"), ("git", "fetch"), ("gh", "pr", "list")):
            with self.subTest(command=command):
                self.assertEqual(self.decision(*command), "forbidden")

    def test_no_rule_holds_the_shell_wrapper_of_an_unsplit_script(self):
        # RV-310, accepted risk: a rule cannot look inside the script, and one on `bash -lc`
        # would also prompt for routine lines such as `git status 2>&1`.
        for script in ("git log >&'$''(git merge --help)'", "git status --short 2>&1"):
            with self.subTest(script=script):
                self.assertIsNone(self.decision("/bin/bash", "-lc", script))


if __name__ == "__main__":
    unittest.main()
