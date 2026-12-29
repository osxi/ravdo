"""`worker finish` with a shared main when a push is refused or the run is stopped (RV-410, AC 2).

After every one of them, running finish again completes the slice.
"""

import contextlib
import json
import unittest
from collections.abc import Callable
from pathlib import Path
from unittest.mock import patch

import support
import test_worker_shared_finish as shared
from ravdo import (
    config,
    launcher,
    owed,
    shared_main,
    worker_common,
    worker_finish,
    worker_linked,
    worker_state,
    workflow,
)

git = support.git


class RefusedPushTest(shared.SharedBase):
    def setUp(self):
        super().setUp()
        self.write(self.root, "backlog/new.md", "n\n")

    def hook(self, script: str) -> Path:
        """A hook of the remote that judges each push; it reads `old new ref`."""
        no_pause = patch.object(shared_main, "REFUSED_PAUSES", ())
        no_pause.start()
        self.addCleanup(no_pause.stop)
        path = self.remote / "hooks/pre-receive"
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"#!/bin/sh\n{script}\n")
        path.chmod(0o755)
        return path

    def test_a_push_the_remote_never_takes_is_not_tried_again(self):
        hook = self.hook("echo no entry; exit 1")
        with self.stubbed():
            self.assertIn("no entry", self.refused())
        self.assertEqual(self.full_checks(), 1)
        self.assert_untouched()
        hook.unlink()
        with self.stubbed():
            self.ok()
        self.assert_landed("backlog/new.md")

    def test_a_push_that_landed_although_git_said_otherwise_counts(self):
        real = shared_main.run

        def lost_answer(where, *args):
            done = real(where, *args)
            return (1, "timed out") if args[0] == "push" else done

        with self.stubbed(), patch.object(shared_main, "run", lost_answer):
            self.ok()
        self.assert_landed("backlog/new.md")

    def test_a_push_that_loses_the_race_is_made_again(self):
        """The slice's, and then the board's: each onto what the other clone had just pushed."""
        real = shared_main.push
        moves = [self.other_lands_code(1), None, self.other_lands_code(2)]

        def push(*args):
            move = moves.pop(0) if moves else None
            if move:
                move()
            return real(*args)

        with self.stubbed(), patch.object(shared_main, "push", push):
            self.assertEqual(self.ok().count("pushed main first"), 2)
        self.assert_landed("backlog/new.md", "other1.txt", "other2.txt")
        self.assertEqual(self.full_checks(), 2)

    def test_a_refused_board_push_is_completed_by_a_second_run(self):
        hook = self.hook('read old new ref; test -z "$(git ls-tree $new backlog/new.md)"')
        with self.stubbed():
            self.refused()
        self.assertFalse(self.wt.exists())
        self.assertIn("more.txt", self.on_remote())
        self.assertNotIn("backlog/new.md", self.on_remote())
        cfg = config.load(self.root)
        self.assertIsNotNone(worker_linked.load(cfg, "RV-8"))
        task = {"RV-8": {"id": "RV-8", "status": "In Progress", "title": "x"}}
        commands = [step["command"] for step in owed.steps(cfg, task, [])]
        self.assertEqual(commands, [f"{cfg.cli} worker finish RV-8"])
        with self.assertRaises(workflow.Refused) as refusal:
            workflow.check_finished(cfg)
        self.assertNotIn("link its workflow folder", str(refusal.exception))
        hook.unlink()
        self.other_lands_code()()
        with self.stubbed():
            self.ok()
        self.assertEqual(self.full_checks(), 0)
        self.assert_landed("backlog/new.md", "other1.txt")

    def test_a_second_run_on_another_branch_does_not_commit_the_board_there(self):
        with self.stubbed(), patch.object(worker_finish, "commit_board", side_effect=OSError("x")):
            self.refused()
        self.assertFalse(self.wt.exists())
        git(self.root, "checkout", "-qb", "side")
        before = self.head(self.root)
        with self.stubbed():
            self.assertIn("no longer on main", self.refused())
        self.assertEqual(self.head(self.root), before)
        self.assertIn("backlog/new.md", git(self.root, "status", "--porcelain", "-uall"))
        git(self.root, "checkout", "-q", "main")
        with self.stubbed():
            self.ok()
        self.assert_landed("backlog/new.md")

    def test_code_committed_during_the_close_out_is_not_pushed_unchecked(self):
        real = worker_finish.keep_handoff

        def keep(*args):
            (self.root / "unchecked.txt").write_text("x\n")
            git(self.root, "add", "unchecked.txt")
            git(self.root, "commit", "-qm", "unchecked")
            return real(*args)

        with self.stubbed(), patch.object(worker_finish, "keep_handoff", keep):
            self.assertIn("unchecked.txt", self.refused())
        self.assertNotIn("unchecked.txt", self.on_remote())
        git(self.root, "push", "-q")
        with self.stubbed():
            self.ok()
        self.assert_landed("backlog/new.md", "unchecked.txt")


class StopBase(shared.SharedBase):
    """`finish` is stopped before one of the steps that change something, then run again. Stopping
    before one that only reads leaves the same state as stopping before the next that does not."""

    READS = {"config", "diff", "ls-files", "ls-tree", "merge-base", "rev-list", "rev-parse"}
    READS |= {"status", "symbolic-ref"}
    LANDS = ("backlog/new.md", "backlog/mine.txt", "other1.txt")

    def finish_counted(self, before_step: Callable[[str], None] = lambda step: None) -> None:
        def counted(label, real):
            def call(*args, **options):
                if label not in ("git_run", "run") or args[1] not in self.READS:
                    before_step(f"{label} {' '.join(str(a) for a in args[1:3])}")
                return real(*args, **options)

            return call

        seams = [
            (worker_common, "git_run"),
            (shared_main, "run"),
            (worker_finish, "read_ci"),
            (worker_finish, "keep_handoff"),
            (worker_state, "drop"),
            (worker_linked, "save"),
            (worker_linked, "clear"),
            (launcher.Launcher, "call"),
        ]
        with contextlib.ExitStack() as stack:
            for owner, name in seams:
                stack.enter_context(patch.object(owner, name, counted(name, getattr(owner, name))))
            cli = counted("run_cli", lambda *_: 0)
            stack.enter_context(patch.object(worker_common, "run_cli", cli))
            self.ok()

    def fresh(self, name: str) -> None:
        """Every branch differs: the remote one, the local one and the slice; and the board is
        edited."""
        self.project(name)
        self.other_lands_code()()
        self.claims_here()
        self.write(self.root, "backlog/new.md", "n\n")

    def steps(self) -> list[str]:
        self.fresh("whole")
        steps = []
        self.finish_counted(steps.append)
        self.assert_landed(*self.LANDS)
        return steps

    def run_again(self) -> None:
        if self.wt.exists():
            self.assertNotIn("backlog/new.md", self.on_remote())
        self.finish_counted()
        self.assert_landed(*self.LANDS)

    def stopped_and_run_again(self, chosen: Callable[[int], object]) -> support.Stops:
        self.fresh("stopped")
        stops = support.Stops(self, self.tmp / "stopped", self.run_again, chosen)
        self.finish_counted(stops)
        self.assert_landed(*self.LANDS)
        return stops


class StopTest(StopBase):
    @support.slow
    def test_a_stop_right_after_a_push_is_completed(self):
        steps = self.steps()
        pushes = [n for n, step in enumerate(steps) if step.startswith("run push")]
        self.assertEqual(len(pushes), 2, json.dumps(steps, indent=1))
        stops = self.stopped_and_run_again({n + 1 for n in pushes}.__contains__)
        self.assertEqual(len(stops.stopped), 2, stops.seen)


class EveryStopBase(StopBase):
    """Every second step from `first` on; the rest is in test_worker_shared_finish_odd_stops.py, so
    that the runner does both halves at once."""

    first = 0

    def stop_before_each(self) -> None:
        stops = self.stopped_and_run_again(lambda number: number % 2 == self.first)
        self.assertGreaterEqual(len(stops.seen), 34, "some steps are no longer seen")
        self.assertEqual(stops.stopped, stops.seen[self.first :: 2])


@support.slow
class EvenStopsTest(EveryStopBase):
    def test_a_stop_before_any_even_step_is_completed(self):
        self.stop_before_each()


if __name__ == "__main__":
    unittest.main()
