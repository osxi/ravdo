"""The headless launcher and monitor (RV-346): a worker as a detached background process.

Real temp repositories, worktrees and processes; `claude` and `codex` are fakes on PATH that log
how they were started. No Herdr: the fake one from test_worker.py is removed.
"""

import json
import os
import signal
import subprocess
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
import test_worker as base
from ravdo import (
    config,
    headless,
    launcher,
    launcher_headless,
    monitor,
    worker_common,
    worker_launch,
    worker_sandbox,
    worker_state,
)
from ravdo.telemetry import store

BRANCH = "feat/rv-8-slice"


def git(cwd, *args):
    argv = ["git", "-C", str(cwd), *args]
    return subprocess.run(argv, check=True, capture_output=True, text=True).stdout


FAKE_AGENT = r"""#!/usr/bin/env python3
import json, os, sys, time
state, tool = os.environ["FAKE_DIR"], os.path.basename(sys.argv[0])
def path(name):
    return os.path.join(state, name)
def say(event):
    print(json.dumps(event), flush=True)
call = {"tool": tool, "argv": sys.argv[1:], "cwd": os.getcwd(), "prompt": sys.stdin.read(),
        "env": sorted(os.environ), "leader": os.getsid(0) == os.getpid()}
with open(path("agent.jsonl"), "a") as fh:
    fh.write(json.dumps(call) + "\n")
mode = open(path("mode")).read() if os.path.exists(path("mode")) else "done"
if mode == "reject":
    sys.exit("unsupported model: synthetic")
if tool == "claude":
    say({"type": "system", "subtype": "init"})
    say({"type": "assistant", "message": {"content": [
        {"type": "text", "text": "Reading the task\u001b[31m"},
        {"type": "tool_use", "name": "Bash", "input": {"command": "git status"}}]}})
else:
    say({"type": "thread.started", "thread_id": "thread-1"})
    say({"type": "item.completed", "item": {"type": "agent_message", "text": "Reading"}})
    say({"type": "item.completed",
         "item": {"type": "command_execution", "command": "git diff", "exit_code": 0}})
print("a plain warning line", flush=True)
if mode == "work":
    while not os.path.exists(path("finish")):
        time.sleep(0.02)
if mode == "limit":
    say({"type": "result", "subtype": "success", "is_error": True, "result": "usage limit"}
        if tool == "claude" else {"type": "turn.failed", "error": {"message": "usage limit"}})
    time.sleep(0.5)  # an agent may take a moment to end after its error
    sys.exit(1)
say({"type": "result", "subtype": "success", "is_error": False, "result": "All done"}
    if tool == "claude" else {"type": "turn.completed", "usage": {}})
"""


def until(test, seconds=10):
    deadline = time.monotonic() + seconds
    while not test():
        assert time.monotonic() < deadline, "timed out"
        time.sleep(0.02)


class HeadlessBase(base.WorkerTestBase):
    worker_toml = '[worker]\nlauncher = "headless"\n'

    def setUp(self):
        super().setUp()
        (self.bin / "herdr").unlink()
        for tool in ("claude", "codex"):
            (self.bin / tool).write_text(FAKE_AGENT)
            (self.bin / tool).chmod(0o755)
        git(self.root, "config", "user.name", "t")
        git(self.root, "config", "user.email", "t@example.invalid")  # privacy-ok
        (self.root / ".gitignore").write_text("reports/\n*.local.*\n")
        (self.root / "ravdo.toml").write_text(base.TOML + self.worker_toml)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "base")
        self.cfg = config.load(self.root)
        self.wt = self.tmp / ".ravdo-worktrees" / "repo" / "feat-rv-8-slice"
        for name, value in (("START_SECONDS", 3), ("SETTLE_SECONDS", 0.1), ("TERM_SECONDS", 2)):
            patcher = patch.object(launcher_headless, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.addCleanup(self.end)

    def end(self):
        """Let a fake agent that still works finish, so no process outlives the test."""
        (self.state / "finish").touch()
        for path in (self.root / "reports/workers").glob("*/agent.json"):
            agent = json.loads(path.read_text())
            until(lambda agent=agent: not headless.alive(agent))

    def mode(self, value):
        (self.state / "mode").write_text(value)

    def launch(self, kind="claude"):
        model = "sonnet" if kind == "claude" else "gpt-x"
        return self.run_worker("launch", "8", "slice", kind, model, "high", "none", "Note.")

    def started(self):
        path = self.state / "agent.jsonl"
        return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []

    def agent(self):
        return worker_state.agent(self.root, self.wt)


class LaunchTest(HeadlessBase):
    def test_claude_runs_detached_in_a_new_worktree(self):
        hidden = {"RAVDO_ROOT": "x", "CLAUDECODE": "1", "HERDR_PANE_ID": "x"}
        with patch.dict(os.environ, {**hidden, "ANTHROPIC_API_KEY": "synthetic"}):
            rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        call = self.started()[0]
        self.assertEqual(call["cwd"], str(self.wt))
        self.assertTrue(call["leader"], "the agent must lead its own session")
        self.assertEqual(git(self.wt, "branch", "--show-current").strip(), BRANCH)
        agent = self.agent()
        self.assertEqual(
            call["argv"],
            ["-p", "--session-id", agent["session"], "--output-format", "stream-json", "--verbose"]
            + ["--model", "sonnet", "--effort", "high", "--permission-mode", "dontAsk"],
        )
        self.assertIn("Note.", call["prompt"])
        self.assertIn(f"{self.wt}/reports/rv-8-handoff.md", call["prompt"])
        self.assertIn("your process ends with your turn", call["prompt"])
        self.assertTrue((self.wt / worker_launch.CLAUDE_PERMISSIONS).is_file())
        self.assertFalse(set(hidden) & set(call["env"]))
        self.assertIn("ANTHROPIC_API_KEY", call["env"])  # the agent signs in with it
        self.assertIn(f"worker watch rv8 {self.wt}", out)
        self.assertNotIn("launcher:", out)  # configured, so nothing was picked

    def test_codex_runs_exec_in_its_own_sandbox(self):
        rc, out, err = self.launch("codex")
        self.assertEqual(rc, 0, err)
        self.assertEqual(
            self.started()[0]["argv"],
            ["exec", "--json", "-m", "gpt-x", "-c", "model_reasoning_effort=high"]
            + ["-c", "sandbox_mode=workspace-write", "-c", "approval_policy=never", "-"],
        )
        self.assertTrue((self.wt / worker_common.CODEX_PERMISSIONS).is_file())

    def test_every_turn_of_an_unsandboxed_claude_worker_warns_once(self):
        def warned(err):
            self.assertEqual(err.count("not contained"), 1, err)
            self.assertIn("settings and hooks", err)
            self.assertIn("without asking for folder trust", err)
            self.assertNotIn("launching without", err)  # the general note; one is enough

        self.mode("reject")
        rc, _, err = self.launch()
        self.assertEqual(rc, 1)
        warned(err)
        self.mode("done")
        rc, _, err = self.run_worker("resume", "8", "claude", "sonnet", "high", "none", "Note.")
        self.assertEqual(rc, 0, err)
        warned(err)
        until(lambda: not headless.alive(self.agent()))
        rc, _, err = self.run_worker("send", "RV-8", "fix")
        self.assertEqual(rc, 0, err)
        warned(err)

    def test_a_codex_worker_has_its_own_sandbox_and_no_warning(self):
        rc, _, err = self.launch("codex")
        self.assertEqual(rc, 0, err)
        self.assertNotIn("not contained", err)

    def test_launch_returns_while_the_worker_runs(self):
        self.mode("work")
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        agent = self.agent()
        self.assertTrue(headless.alive(agent))
        self.assertEqual(self.status(), "working")
        (self.state / "finish").touch()
        until(lambda: self.status() == "gone")

    def status(self):
        req = {"worker": "rv8", "worktree": str(self.wt)}
        return monitor.resolve(self.cfg, self.wt).call("status", payload=req)["status"]

    def test_a_rejected_start_fails_and_resume_starts_it_again(self):
        self.mode("reject")
        rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn("unsupported model: synthetic", err)
        self.assertIn("worker resume 8 claude sonnet high none Note.", err)
        self.assertNotIn("launched", out)
        self.mode("done")
        rc, out, err = self.run_worker("resume", "8", "claude", "sonnet", "high", "none", "Note.")
        self.assertEqual(rc, 0, err)
        first, second = self.started()
        self.assertEqual(first["prompt"], second["prompt"])
        self.assertNotEqual(first["argv"][2], second["argv"][2])  # a session id is used once
        self.assertIn("resumed rv8", out)

    def test_an_error_result_at_startup_fails(self):
        # Long enough for a loaded machine to log the error; the agent's exit comes later still.
        patcher = patch.object(launcher_headless, "SETTLE_SECONDS", 0.4)
        patcher.start()
        self.addCleanup(patcher.stop)
        for kind in ("claude", "codex"):
            with self.subTest(kind=kind):
                self.mode("limit")
                rc, out, err = self.launch(kind)
                self.assertEqual(rc, 1)
                self.assertIn("usage limit", err)
                git(self.root, "worktree", "remove", "--force", str(self.wt))
                git(self.root, "branch", "-D", BRANCH)

    def test_a_missing_agent_program_creates_nothing(self):
        with patch.object(launcher_headless.shutil, "which", return_value=None):
            rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn("claude is not on PATH", err)
        self.assertFalse(self.wt.exists())
        self.assertEqual(git(self.root, "branch", "--list", BRANCH), "")

    def test_a_removed_worktree_still_belongs_to_the_project_in_telemetry(self):
        from ravdo.telemetry import settings

        self.assertTrue(settings.load(self.cfg).owns_removed(str(self.wt), BRANCH))


class ChoiceTest(HeadlessBase):
    worker_toml = ""

    def choose(self, installed, **table):
        cfg = config.Config(self.root, config.merge(self.cfg.data, {"worker": table}))
        with patch.object(launcher, "herdr_installed", return_value=installed):
            return launcher.resolve(cfg).name, monitor.resolve(cfg).name

    def test_herdr_when_installed_else_headless_and_config_wins(self):
        self.assertEqual(self.choose(True), ("herdr", "herdr"))
        self.assertEqual(self.choose(False), ("headless", "headless"))
        self.assertEqual(self.choose(False, launcher="herdr"), ("herdr", "herdr"))
        self.assertEqual(self.choose(True, launcher="headless"), ("headless", "headless"))
        self.assertEqual(self.choose(False, monitor="herdr"), ("headless", "herdr"))

    def test_launch_says_which_it_picked(self):
        with patch.object(launcher, "herdr_installed", return_value=False):
            rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertIn("launcher: headless (Herdr is not installed", out)

    def test_a_headless_worker_stays_headless_when_herdr_arrives(self):
        with patch.object(launcher, "herdr_installed", return_value=False):
            self.assertEqual(self.launch()[0], 0)
        with patch.object(launcher, "herdr_installed", return_value=True):
            self.assertEqual(launcher.resolve(self.cfg, self.wt).name, "headless")
            self.assertEqual(monitor.resolve(self.cfg, self.wt).name, "headless")
            self.assertEqual(launcher.resolve(self.cfg).name, "herdr")


class CorrectionTest(HeadlessBase):
    def test_read_shows_progress_without_control_characters(self):
        self.assertEqual(self.launch()[0], 0)
        until(lambda: not headless.alive(self.agent()))
        rc, out, err = self.run_worker("read", "RV-8")
        self.assertEqual(rc, 0, err)
        for text in ("rv8 (claude)", "Reading the task", "Bash: git status", "a plain warning"):
            self.assertIn(text, out)
        self.assertIn("All done", out)
        self.assertNotIn("\x1b", out)

    def test_send_resumes_the_same_claude_session_with_the_same_flags(self):
        self.assertEqual(self.launch()[0], 0)
        until(lambda: not headless.alive(self.agent()))
        rc, out, err = self.run_worker("send", "RV-8", "- fix the test")
        self.assertEqual(rc, 0, err)
        first, second = self.started()
        session = first["argv"][2]
        self.assertEqual(second["argv"][:3], ["-p", "--resume", session])
        self.assertEqual(second["argv"][3:], first["argv"][3:])
        self.assertEqual((second["cwd"], second["prompt"]), (str(self.wt), "- fix the test"))
        self.assertIn(f"worker watch rv8 {self.wt}", out)
        self.assertIn("reports/rv-8-handoff.md 0 'Review fixes'", out)

    def corrections(self):
        rows = store.resolve(self.cfg).load(store.OUTCOMES)
        return rows.get("RV-8:corrections", {}).get("value")

    def handoff(self, text):
        path = self.wt / "reports/rv-8-handoff.md"
        path.parent.mkdir(exist_ok=True)
        path.write_text(text)

    def test_a_correction_round_is_counted_only_after_a_complete_handoff(self):
        self.assertEqual(self.launch()[0], 0)
        self.assertEqual(self.corrections(), 0)
        for text, count in (("half done\n", 0), ("done\nHANDOFF COMPLETE\n", 1)):
            until(lambda: not headless.alive(self.agent()))
            self.handoff(text)
            rc, out, err = self.run_worker("send", "RV-8", "go on")
            self.assertEqual(rc, 0, err)
            self.assertEqual(self.corrections(), count)

    def test_a_correction_that_was_not_sent_is_not_counted(self):
        self.mode("work")
        self.assertEqual(self.launch()[0], 0)
        self.handoff("HANDOFF COMPLETE\n")
        self.assertEqual(self.run_worker("send", "RV-8", "fix")[0], 1)
        self.assertEqual(self.corrections(), 0)

    def test_a_store_that_fails_does_not_hide_that_the_message_was_sent(self):
        self.assertEqual(self.launch()[0], 0)
        until(lambda: not headless.alive(self.agent()))
        self.handoff("HANDOFF COMPLETE\n")
        with patch.object(store, "resolve", side_effect=OSError("synthetic")):
            rc, out, err = self.run_worker("send", "RV-8", "fix")
        self.assertEqual(rc, 0, err)
        self.assertIn("worker watch rv8", out)
        self.assertIn("telemetry outcome RV-8 corrections", err)

    def test_send_resumes_the_codex_thread_from_its_log(self):
        self.assertEqual(self.launch("codex")[0], 0)
        for message in ("one", "two"):
            until(lambda: not headless.alive(self.agent()))
            rc, out, err = self.run_worker("send", "RV-8", message)
            self.assertEqual(rc, 0, err)
        calls = self.started()
        self.assertEqual([c["prompt"] for c in calls[1:]], ["one", "two"])
        for call in calls[1:]:
            self.assertEqual(call["argv"][-3:], ["resume", "thread-1", "-"])
            self.assertIn("sandbox_mode=workspace-write", call["argv"])

    def test_send_refuses_while_the_worker_works(self):
        self.mode("work")
        self.assertEqual(self.launch()[0], 0)
        rc, out, err = self.run_worker("send", "RV-8", "fix")
        self.assertEqual(rc, 1)
        self.assertIn("still working", err)
        self.assertEqual(len(self.started()), 1)

    def test_a_worker_that_failed_later_is_gone_with_its_reason(self):
        self.assertEqual(self.launch()[0], 0)
        until(lambda: not headless.alive(self.agent()))
        self.mode("limit")
        rc, out, err = self.run_worker("send", "RV-8", "continue")
        self.assertEqual(rc, 1)
        self.assertIn("usage limit", err)
        handoff = self.wt / "reports/rv-8-handoff.md"
        with patch.object(worker_launch.time, "sleep"):
            rc, out, err = self.run_worker("watch", "rv8", str(self.wt), str(handoff))
        self.assertEqual(rc, 1)
        self.assertIn("agent gone (its turn ended: usage limit", out)
        self.assertIn("worker send RV-8", out)

    def test_usage(self):
        for args in (["read"], ["send", "RV-8"], ["send", "RV-8", ""]):
            self.assertEqual(self.run_worker(*args)[0], 2)


class StopTest(HeadlessBase):
    def stop(self):
        req = {"worker": "rv8", "worktree": str(self.wt)}
        return launcher.resolve(self.cfg, self.wt).call("stop", payload=req)

    def test_stop_ends_the_worker_and_its_children(self):
        self.mode("work")
        self.assertEqual(self.launch()[0], 0)
        agent = self.agent()
        self.assertTrue(self.stop()["stopped"])
        self.assertFalse(headless.alive(agent))
        self.assertTrue(self.stop()["stopped"])  # already ended

    def test_a_reused_pid_is_never_signaled(self):
        self.assertEqual(self.launch()[0], 0)
        until(lambda: not headless.alive(self.agent()))
        if not headless.STAT.exists():
            time.sleep(1.1)  # macOS tells start times in whole seconds; a pid returns much later
        other = subprocess.Popen(["sleep", "30"], start_new_session=True)
        self.addCleanup(other.wait)
        self.addCleanup(other.kill)
        worker_state.save_agent(self.root, {**self.agent(), "pid": other.pid})
        self.assertFalse(headless.alive(self.agent()))
        with patch.object(os, "killpg") as kill:
            self.stop()
        kill.assert_not_called()
        self.assertIsNone(other.poll())

    def test_a_stubborn_worker_is_killed(self):
        proc = subprocess.Popen(
            ["sh", "-c", "trap '' TERM; echo up; while :; do sleep 0.05; done"],
            stdout=subprocess.PIPE,
            start_new_session=True,
        )
        self.addCleanup(proc.stdout.close)
        self.addCleanup(proc.wait)
        proc.stdout.readline()
        agent = {"worker": "rv8", "pid": proc.pid, **headless.identity(proc.pid)}
        with patch.object(launcher_headless, "TERM_SECONDS", 0.2):
            launcher_headless.end(agent)
        self.assertEqual(proc.wait(), -signal.SIGKILL)

    def test_another_process_namespace_is_an_error_not_an_ended_worker(self):
        if not Path("/proc/self/ns/pid").exists():
            self.skipTest("no process namespaces here")
        agent = {"worker": "rv8", "pid": os.getpid(), **headless.identity(os.getpid())}
        self.assertTrue(headless.alive(agent))
        with self.assertRaisesRegex(RuntimeError, "process namespace"):
            headless.alive({**agent, "namespace": "pid:[1]"})


class CloseTest(HeadlessBase):
    def close(self):
        with patch.object(worker_common, "run_cli", return_value=0):
            return self.run_worker("close", "RV-8")

    def test_close_stops_the_worker_and_leaves_nothing(self):
        for kind in ("claude", "codex"):
            with self.subTest(kind=kind):
                (self.state / "finish").unlink(missing_ok=True)
                self.mode("work")
                self.assertEqual(self.launch(kind)[0], 0)
                agent = self.agent()
                # A codex worker has no sandbox record; its folder must still free commondir.
                worker_state.hold_commondir(self.root)
                rc, out, err = self.close()
                self.assertEqual(rc, 0, err)
                self.assertFalse(headless.alive(agent))
                self.assertFalse(self.wt.exists())
                self.assertFalse(worker_state.folder(self.root, BRANCH).exists())
                self.assertFalse((self.root / ".git/commondir").exists())
                git(self.root, "branch", "-D", BRANCH)

    def test_a_launcher_without_stop_never_loses_a_live_workers_worktree(self):
        self.assertEqual(self.launch()[0], 0)
        until(lambda: not headless.alive(self.agent()))
        worker_state.drop(self.root, BRANCH)
        fixture = Path(__file__).parent / "fixtures/ravdo-launcher-git"
        for table in ({}, {"monitor": str(self.bin / "probe")}):
            with self.subTest(table=table):
                probe = self.bin / "probe"
                probe.write_text(
                    '#!/bin/sh\ncat >/dev/null\n[ "$1" = status ] && echo \'{"status": "idle"}\' '
                    '|| echo \'{"protocol": 1, "name": "p", "verbs": ["capabilities", "status"]}\''
                )
                probe.chmod(0o755)
                self.cfg.data["worker"] = {"launcher": str(fixture), **table}
                rc, out, err = self.close()
                self.assertEqual(rc, 1)
                self.assertIn("`stop`", err)
                self.assertTrue(self.wt.exists())
        probe.write_text(probe.read_text().replace("idle", "gone"))
        rc, out, err = self.close()
        self.assertEqual(rc, 0, err)
        self.assertFalse(self.wt.exists())


class SandboxedTest(HeadlessBase):
    def setUp(self):
        super().setUp()
        self.sandbox_ready(None)
        home = self.tmp / "home"
        home.mkdir()
        patcher = patch.dict(
            os.environ, {"HOME": str(home), "RAVDO_CPU_DIR": str(self.tmp / "cpu")}
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.forget)

    def forget(self):
        for record in worker_state.records(self.root):
            worker_state.forget(self.root, record)

    def test_the_worker_gets_the_sandbox_and_keeps_it_in_a_correction(self):
        rc, out, err = self.launch()
        self.assertEqual(rc, 0, err)
        self.assertNotIn("not contained", err)
        settings = worker_state.folder(self.root, BRANCH) / worker_state.SETTINGS
        self.assertTrue(settings.is_file())
        self.assertEqual(git(self.wt, "rev-parse", "--abbrev-ref", "HEAD").strip(), "HEAD")
        until(lambda: not headless.alive(self.agent()))
        rc, out, err = self.run_worker("send", "RV-8", "fix")
        self.assertEqual(rc, 0, err)
        for call in self.started():
            self.assertTrue(worker_sandbox.started_with(["claude", *call["argv"]], settings))
        until(lambda: not headless.alive(self.agent()))
        settings.unlink()
        rc, out, err = self.run_worker("send", "RV-8", "fix")
        self.assertEqual(rc, 1)
        self.assertIn("settings.json", err)
        self.assertEqual(len(self.started()), 2)

    def test_a_failed_preparation_starts_no_agent(self):
        with patch.object(worker_sandbox, "prepare_command", return_value=["false"]):
            rc, out, err = self.launch()
        self.assertEqual(rc, 1)
        self.assertIn("no agent was started", err)
        self.assertEqual(self.started(), [])


if __name__ == "__main__":
    unittest.main()
