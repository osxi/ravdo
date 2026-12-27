"""`ravdo worker launch` refuses a worker above policy.max_workers or policy.max_codex (RV-388).

Real git worktrees stand for the workers; the Herdr monitor answers per agent name.
"""

import json
import os
import subprocess
import unittest
from unittest.mock import patch

import support  # noqa: F401
import test_worker as base
from ravdo import headless, monitor_herdr, worker_launch, worker_state

git = base.git


class LimitsBase(base.WorkerTestBase):
    def setUp(self):
        super().setUp()
        git(self.root, "config", "user.name", "t")
        git(self.root, "config", "user.email", "t@example.invalid")  # privacy-ok
        (self.root / ".gitignore").write_text("reports/\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "base")
        self.policy(max_workers=2, max_codex=1, codex_starts_per_hour=0)
        self.agents: dict[str, str] = {}
        probe = patch.object(monitor_herdr, "herdr", self.agent_get)
        probe.start()
        self.addCleanup(probe.stop)

    def policy(self, **values):
        self.cfg.data["policy"].update(values)

    def agent_get(self, *args):
        status = self.agents.get(args[2])
        if status is None:
            return subprocess.CompletedProcess(args, 1, "", "no such agent")
        said = json.dumps({"result": {"agent": {"agent_status": status}}})
        return subprocess.CompletedProcess(args, 0, said, "")

    def worktree(self, num, status=None, kind="claude", slug="slice", name=None):
        """A launched worker's worktree; with `status`, its agent is running in that state."""
        wt = self.tmp / f"wt-{num}-{slug}"
        git(self.root, "worktree", "add", "-qb", f"feat/rv-{num}-{slug}", str(wt))
        for item in worker_launch.permission_files(kind):
            (wt / item["path"]).parent.mkdir(parents=True, exist_ok=True)
            (wt / item["path"]).write_text(item["content"])
        if status:
            self.agents[name or f"rv{num}"] = status
        return wt

    def handoff(self, wt, num, last="HANDOFF COMPLETE"):
        (wt / "reports").mkdir(exist_ok=True)
        (wt / "reports" / f"rv-{num}-handoff.md").write_text(f"# RV-{num}\n\n{last}\n")

    def launch(self, kind="claude"):
        model = "sonnet" if kind == "claude" else "gpt-x"
        return self.run_worker("launch", "8", "worker-cmd", kind, model, "high", "none", "")

    def created(self):
        return [c for c in self.calls() if c[:2] == ["worktree", "create"]]

    def assert_refused(self, kind="claude"):
        rc, out, err = self.launch(kind)
        self.assertEqual(rc, 1, out + err)
        self.assertEqual(self.created(), [])
        self.assertFalse(any(c[:2] == ["agent", "start"] for c in self.calls()))
        return err

    def assert_launched(self, kind="claude"):
        rc, out, err = self.launch(kind)
        self.assertEqual(rc, 0, err)


class MaxWorkersTest(LimitsBase):
    def test_a_launch_above_max_workers_is_refused_naming_the_live_workers(self):
        self.worktree(5, "working")
        self.worktree(6, "blocked", kind="codex")
        err = self.assert_refused()
        self.assertIn("policy.max_workers is 2", err)
        self.assertIn("rv5 (RV-5, claude, working)", err)
        self.assertIn("rv6 (RV-6, codex, blocked)", err)
        self.assertIn("worker finish <ID>", err)

    def test_a_launch_up_to_the_limit_passes(self):
        self.worktree(5, "working")
        self.assert_launched()

    def test_a_crashed_or_closed_worker_frees_its_slot(self):
        self.worktree(5)  # its agent is gone
        closed = self.worktree(6, "working")
        git(self.root, "worktree", "remove", "--force", str(closed))
        self.worktree(7, "working")
        self.assert_launched()

    def test_a_worktree_deleted_by_hand_frees_its_slot(self):
        lost = self.worktree(5, "working")
        support.shutil.rmtree(lost)
        self.worktree(6, "working")
        self.assert_launched()

    def test_a_finished_worker_frees_its_slot_while_its_agent_still_waits(self):
        for num, status in ((5, "idle"), (6, "done")):
            self.handoff(self.worktree(num, status), num)
        self.assert_launched()

    def test_an_idle_worker_without_a_finished_handoff_holds_its_slot(self):
        self.handoff(self.worktree(5, "idle"), 5, last="still going")
        self.worktree(6, "done")
        err = self.assert_refused()
        self.assertIn("rv5 (RV-5, claude, idle)", err)

    def test_a_correction_round_holds_its_slot_over_the_old_handoff(self):
        for num in (5, 6):
            self.handoff(self.worktree(num, "working"), num)
        self.assert_refused()

    def test_a_sandboxed_worker_on_a_detached_head_is_counted(self):
        self.policy(max_workers=1)
        wt = self.worktree(5, "working")
        git(wt, "checkout", "-q", "--detach")
        record = {"task": "RV-5", "branch": "feat/rv-5-slice", "worktree": str(wt), "tip": "x"}
        worker_state.save(self.root, record)
        self.assertIn("rv5", self.assert_refused())

    def test_a_worker_launched_under_another_agent_name_is_counted(self):
        self.policy(max_workers=1)
        with patch.dict(os.environ, {"AGENT_NAME": "rv8-b"}):
            self.assert_launched()
        # What Herdr made; the fake only makes a folder.
        git(self.root, "worktree", "add", "-qb", "feat/rv-8-worker-cmd", str(self.tmp / "made"))
        self.agents["rv8-b"] = "working"
        (self.state / "calls.jsonl").unlink()
        self.assertIn("rv8-b (RV-8, claude, working)", self.assert_refused())

    def test_a_refused_relaunch_on_a_live_branch_keeps_that_workers_name(self):
        self.policy(max_workers=2)
        with patch.dict(os.environ, {"AGENT_NAME": "rv8-b"}):
            self.assert_launched()
        git(self.root, "worktree", "add", "-qb", "feat/rv-8-worker-cmd", str(self.tmp / "made"))
        self.agents["rv8-b"] = "working"
        with patch.dict(os.environ, {"FAKE_START_FAILS": "1"}):  # as the branch exists
            self.assertEqual(self.launch()[0], 1)
        self.policy(max_workers=1)
        (self.state / "calls.jsonl").unlink()
        self.assertIn("rv8-b", self.assert_refused())

    def test_two_worktrees_of_one_agent_name_hold_one_slot(self):
        self.worktree(5, "working", slug="first")
        self.worktree(5, slug="second")
        self.assert_launched()

    def test_two_headless_workers_of_one_agent_name_hold_two_slots(self):
        for slug in ("first", "second"):
            agent = {
                "worker": "rv5",
                "branch": f"feat/rv-5-{slug}",
                "worktree": str(self.worktree(5, slug=slug)),
                "kind": "claude",
                "pid": os.getpid(),  # a process that runs
                **headless.identity(os.getpid()),
            }
            worker_state.save_agent(self.root, agent)
        self.assertIn("2 workers hold a slot", self.assert_refused())

    def test_a_handoff_that_is_not_utf8_does_not_stop_the_launch(self):
        self.policy(max_workers=1)
        wt = self.worktree(5, "idle")
        (wt / "reports").mkdir(exist_ok=True)
        (wt / "reports" / "rv-5-handoff.md").write_bytes(b"\xff\nHANDOFF COMPLETE\n")
        self.assert_launched()

    def test_unknown_liveness_holds_the_slot_and_names_the_command_that_frees_it(self):
        self.policy(max_workers=1)
        wt = self.worktree(5)
        worker_state.save_agent(
            self.root,
            {
                "worker": "rv5",
                "branch": "feat/rv-5-slice",
                "worktree": str(wt),
                "kind": "claude",
                "pid": 4321,
                "started": "then",
                "namespace": "another",
            },
        )
        err = self.assert_refused()
        self.assertIn("rv5 (RV-5, claude, liveness unknown)", err)
        self.assertIn("another process namespace", err)
        self.assertIn(f"git worktree remove {wt}", err)
        self.assertNotIn("git branch", err)

    def test_an_unknown_detached_worker_keeps_its_commits_before_it_is_removed(self):
        self.policy(max_workers=1)
        self.cfg.data["worker"] = {"launcher": "./byo"}  # and no monitor: nothing can tell
        wt = self.worktree(5)
        git(wt, "checkout", "-q", "--detach")
        record = {"task": "RV-5", "branch": "feat/rv-5-slice", "worktree": str(wt), "tip": "x"}
        worker_state.save(self.root, record)
        err = self.assert_refused()
        self.assertIn("no [worker] monitor", err)
        head = subprocess.run(
            ["git", "-C", str(wt), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
        self.assertIn(f"git branch feat/rv-5-slice-kept {head[:12]}", err)
        self.assertIn(f"git worktree remove {wt}", err)


class MaxCodexTest(LimitsBase):
    def test_a_codex_launch_above_max_codex_is_refused_naming_the_codex_workers(self):
        self.policy(max_workers=3)
        self.worktree(5, "working")
        self.worktree(6, "working", kind="codex")
        err = self.assert_refused("codex")
        self.assertIn("policy.max_codex is 1", err)
        self.assertIn("rv6 (RV-6, codex, working)", err)
        self.assertNotIn("rv5", err)
        self.assert_launched("claude")

    def test_a_finished_codex_worker_with_uncommitted_work_frees_its_slot(self):
        self.handoff(self.worktree(6, "done", kind="codex"), 6)
        self.assert_launched("codex")

    def test_zero_allows_no_codex_worker(self):
        self.policy(max_codex=0)
        self.assertIn("policy.max_codex is 0", self.assert_refused("codex"))


class ResumeAtTheLimitTest(LimitsBase):
    def test_resume_of_an_existing_worker_is_not_counted_twice(self):
        self.policy(max_workers=1)
        wt = self.worktree(8, kind="codex")
        agent = {"agent": "codex", "agent_status": "idle", "pane_id": "p9", "cwd": str(wt)}
        os.environ["FAKE_AGENTS"] = json.dumps([agent])
        rc, out, err = self.run_worker("resume", "8", "codex", "gpt-x", "high", "none", "")
        self.assertEqual(rc, 0, err)
        self.policy(max_workers=2)
        self.agents["rv8"] = "working"
        self.worktree(5, "working")
        err = self.assert_refused()
        self.assertIn("2 workers hold a slot", err)
        self.assertEqual(err.count("rv8 (RV-8"), 1, err)


if __name__ == "__main__":
    unittest.main()
