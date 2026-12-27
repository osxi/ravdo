"""`worker launch`, `resume` and `commit` with `[policy] shared_main`: one task, one owner (RV-412).

Two real clones of one bare remote. Only the launcher is a fake: it makes the worktree, or fails,
and keeps what the remote knew at that moment.
"""

import contextlib
import io
import os
import shutil
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import support
import test_renumber_tasks as tasks
import test_worker_land as land
import test_worker_shared_finish as shared
from ravdo import (
    board_backend,
    config,
    launcher,
    shared_main,
    worker,
    worker_common,
    worker_finish,
    worker_launch,
    worker_sandbox,
)

git = support.git
TASK = "RV-8"
CLAIM = "Claim RV-8 for rv8"


class FakeLauncher:
    """Starts a worker in the clone `root`; `broken` fails before the agent has its contract, with
    or without a worktree left behind."""

    name = "fake"

    def __init__(self, root: Path):
        self.root, self.wt = root, root.parent / f"wt-{root.name}"
        self.broken = ""
        self.calls: list[str] = []
        self.remote_log: list[str] = []

    def capabilities(self) -> dict:
        return {"verbs": ["capabilities", "launch", "resume"]}

    def has(self, verb: str) -> bool:
        return verb in self.capabilities()["verbs"]

    def call(self, verb: str, payload: dict) -> dict:
        self.calls.append(verb)
        self.remote_log = git(self.root, "ls-remote", "origin", "main").split()[:1]
        if verb == "resume":
            return {"resumed": True}
        if self.broken == "early":
            raise RuntimeError("no room for a worktree")
        git(self.root, "worktree", "add", "-qb", payload["branch"], str(self.wt), "main")
        for item in payload["permissions"]:
            (self.wt / item["path"]).parent.mkdir(parents=True, exist_ok=True)
            (self.wt / item["path"]).write_text(item["content"])
        if self.broken:
            raise RuntimeError("agent_not_ready; then use `worker resume`")
        handoff = self.wt / payload["handoff"]
        return {"worktree": str(self.wt), "handoff": str(handoff), "base": "main"}


class ClaimBase(shared.SharedBase):
    """Coordinators a and b, and RV-8 that nobody has claimed."""

    def project(self, name: str) -> None:
        at = self.tmp / name
        made = support.template(("two clones",), lambda to: shared.build(to, self.files))
        shutil.copytree(made, at, symlinks=True)
        self.remote, self.a, self.b = at / "remote.git", at / "a", at / "b"
        self.root, self.other = self.a, self.b
        for clone in (self.a, self.b):
            git(clone, "remote", "set-url", "origin", str(self.remote))
        self.start = self.head(self.a)
        self.fakes = {clone: FakeLauncher(clone) for clone in (self.a, self.b)}
        for owner, attribute, value in (
            (launcher, "resolve", lambda cfg, *_: self.fakes[cfg.root]),
            (worker_sandbox, "mode", lambda *_: "off"),
        ):
            patcher = patch.object(owner, attribute, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def run_in(self, clone: Path, *args: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = worker.main(config.load(clone), list(args))
        return rc, out.getvalue(), err.getvalue()

    def launch(self, clone: Path) -> tuple[int, str, str]:
        return self.run_in(clone, "launch", "8", "slice", "claude", "opus", "medium", "none", "n")

    def resume(self, clone: Path) -> tuple[int, str, str]:
        return self.run_in(clone, "resume", "8", "claude", "opus", "medium", "none", "n")

    def works(self, done: tuple[int, str, str]) -> str:
        rc, out, err = done
        self.assertEqual(rc, 0, out + err)
        return out + err

    def stops(self, done: tuple[int, str, str]) -> str:
        rc, out, err = done
        self.assertEqual(rc, 1, out + err)
        return out + err

    def subjects(self) -> list[str]:
        return git(self.remote, "log", "--format=%s", "main").splitlines()

    def status(self, clone: Path) -> str:
        return worker_common.fetch_task(config.load(clone), TASK)["status"]

    def release(self, clone: Path, printed: str) -> None:
        """Run the line that launch printed, as a person would paste it."""
        line = next(x for x in printed.splitlines() if x.startswith("release it with: "))
        edit, _, commit = line.removeprefix("release it with: ").partition(" && ")
        self.assertEqual(commit, f".ravdo/ravdo worker commit {TASK}")
        with contextlib.redirect_stdout(io.StringIO()):
            subprocess.run(edit, shell=True, cwd=clone, check=True, capture_output=True)
        self.works(self.run_in(clone, "commit", TASK))

    def assert_nothing_started(self, clone: Path, main: str) -> None:
        self.assertEqual(self.fakes[clone].calls, [])
        self.assertEqual(git(clone, "rev-parse", "main"), main)
        self.assertEqual(git(clone, "status", "--porcelain"), "")
        self.assertEqual(len(git(clone, "worktree", "list").splitlines()), 1)
        self.assertEqual(git(clone, "branch", "--list", "feat/*"), "")
        self.assertFalse((clone.parent / ".ravdo-worktrees").exists())


class RaceTest(ClaimBase):
    def launch_as_b_claims(self) -> str:
        """a's launch, which stops: b claims between a's look at the remote and a's push."""
        real, left = shared_main.push, [lambda: self.works(self.launch(self.b))]

        def push(*args):
            if left:
                left.pop()()
            return real(*args)

        with patch.object(shared_main, "push", push):
            return self.stops(self.launch(self.a))

    def test_one_person_on_two_machines_in_the_same_second_has_two_claims(self):
        """AC 1, with nothing but the clone to tell the two claims apart."""
        for clone in (self.a, self.b):
            git(clone, "config", "user.name", "one person")
            git(clone, "config", "user.email", "one@example.invalid")  # privacy-ok
        second = "2026-01-01T00:00:00+0000"
        same = {"GIT_AUTHOR_DATE": second, "GIT_COMMITTER_DATE": second}
        with patch.dict(os.environ, same):
            self.assertIn("In Progress already", self.launch_as_b_claims())
        self.assert_nothing_started(self.a, self.start)
        self.assertEqual(self.fakes[self.b].calls, ["launch"])

    def test_of_two_claims_at_once_one_starts_and_the_other_names_the_owner(self):
        """AC 1."""
        said = self.launch_as_b_claims()
        self.assertIn("coordinator b", said)
        self.assertIn(git(self.remote, "rev-parse", "--short=12", "main"), said)
        self.assert_nothing_started(self.a, self.start)
        self.assertEqual(self.fakes[self.b].calls, ["launch"])
        self.assertEqual(self.subjects(), [CLAIM, "framework", "base"])

    def test_the_claim_is_on_the_remote_before_the_worker_starts(self):
        said = self.works(self.launch(self.a))
        remote, local = self.tips()
        self.assertEqual(remote, local)
        self.assertEqual(self.fakes[self.a].remote_log, [remote])
        self.assertEqual(self.subjects(), [CLAIM, "framework", "base"])
        self.assertEqual(git(self.remote, "log", "-1", "--format=%an", "main"), "coordinator a")
        self.assertEqual(self.status(self.a), "In Progress")
        self.assertIn("claimed RV-8", said)
        self.assertEqual(git(self.a, "status", "--porcelain"), "")


@support.slow
class LaunchTest(ClaimBase):
    def test_a_claim_that_was_pushed_before_is_seen_by_the_fetch(self):
        self.works(self.launch(self.b))
        self.assertIn("coordinator b", self.stops(self.launch(self.a)))
        self.assert_nothing_started(self.a, self.start)

    def test_the_claim_of_a_task_with_a_longer_number_is_not_taken_for_this_ones(self):
        self.other_pushes("Claim RV-80 for rv80", backlog__other="x\n")
        self.works(self.launch(self.b))
        said = self.stops(self.launch(self.a))
        self.assertIn(f"({CLAIM})", said)

    def test_a_task_that_another_clone_finished_is_refused(self):
        path = self.b / shared.TASK_FILE
        path.write_text(path.read_text().replace("To Do", "Done"))
        git(self.b, "commit", "-qam", "Record RV-8: board and records")
        git(self.b, "push", "-q")
        self.assertIn("RV-8 is Done", self.stops(self.launch(self.a)))
        self.assert_nothing_started(self.a, self.start)

    def test_a_board_commit_that_is_not_pushed_goes_along(self):
        self.claims_here()
        self.other_claims()
        self.works(self.launch(self.a))
        self.assertLessEqual({"backlog/mine.txt", "backlog/other.txt"}, self.on_remote())
        self.assertEqual(*self.tips())

    def test_unpushed_code_stops_the_launch(self):
        """AC 3."""
        mine = self.commit(self.a, "code", unchecked="x\n")
        said = self.stops(self.launch(self.a))
        self.assertIn("unchecked.txt", said)
        self.assertIn("full check", said)
        self.assert_nothing_started(self.a, mine)
        self.assertEqual(self.head(self.remote), self.start)

    def test_an_uncommitted_edit_of_the_task_stops_before_the_push(self):
        with (self.a / shared.TASK_FILE).open("a") as task:
            task.write("\nedited\n")
        said = self.stops(self.launch(self.a))
        self.assertIn("uncommitted changes", said)
        self.assertEqual(self.fakes[self.a].calls, [])
        self.assertEqual(self.head(self.remote), self.start)

    def test_a_remote_that_does_not_answer_stops_the_launch(self):
        self.remote.rename(self.remote.with_name("gone.git"))
        self.assertIn("cannot fetch main", self.stops(self.launch(self.a)))
        self.assert_nothing_started(self.a, self.start)

    def test_a_board_commit_made_during_the_push_lands_and_the_claim_is_still_ours(self):
        real, left = shared_main.push, [self.claims_here]

        def push(*args):
            done = real(*args)
            if left:
                left.pop()()
            return done

        with patch.object(shared_main, "push", push):
            self.works(self.launch(self.a))
        self.assertEqual(*self.tips())
        self.assertIn("backlog/mine.txt", self.on_remote())
        self.assertEqual(self.subjects().count(CLAIM), 1)
        self.assertEqual(self.fakes[self.a].calls, ["launch"])

    def test_a_claim_whose_push_got_no_answer_is_known_as_ours_the_next_time(self):
        class Stopped(BaseException):
            pass

        real = shared_main.push

        def push(*args):
            real(*args)
            raise Stopped

        with patch.object(shared_main, "push", push), self.assertRaises(Stopped):
            self.launch(self.a)
        self.assertEqual(self.subjects().count(CLAIM), 1)
        self.works(self.launch(self.a))
        self.assertEqual(self.subjects().count(CLAIM), 1)

    def test_a_flat_files_board_is_claimed_the_same_way(self):
        for clone in (self.a, self.b):
            text = (clone / "ravdo.toml").read_text()
            (clone / "ravdo.toml").write_text(text + '[board]\nbackend = "flat-files"\n')
            git(clone, "commit", "-qam", "board")
        board = board_backend.resolve(config.load(self.a))
        board.call("init", payload={"name": "demo", "prefix": "RV"})
        milestone = board.call("milestones")["milestones"][0]["id"]
        task = {"title": "[CORE-001] Synthetic slice", "criteria": ["Works"]}
        made = board.call("create", payload=task | {"milestone": milestone})["task"]["id"]
        git(self.a, "add", "-A")
        git(self.a, "commit", "-qm", "first task")
        git(self.a, "push", "-q")
        git(self.b, "fetch", "-q")
        git(self.b, "reset", "-q", "--hard", "origin/main")
        num = made.partition("-")[2]
        line = ("launch", num, "slice", "claude", "opus", "medium", "none", "n")
        with patch.dict(os.environ, {"RAVDO_ROOT": str(self.a)}):
            self.works(self.run_in(self.a, *line))
        self.assertEqual(git(self.a, "status", "--porcelain"), "")
        self.assertIn("coordinator a", self.stops(self.run_in(self.b, *line)))
        self.assertEqual(self.fakes[self.b].calls, [])

    def test_a_conflict_on_the_board_is_resolved_once_and_the_launch_goes_on(self):
        self.other_pushes("theirs", backlog__same="theirs\n")
        mine = self.commit(self.a, "mine", backlog__same="mine\n")
        self.assertIn("backlog/same.txt", self.stops(self.launch(self.a)))
        self.assertEqual(self.fakes[self.a].calls, [])
        self.assertEqual(self.head(self.a), mine)
        bench = self.a.parent / ".ravdo-worktrees/a/board-rv-8"
        self.write(bench, "backlog/same.txt", "both\n")
        git(bench, "add", "backlog/same.txt")
        git(bench, "commit", "-q", "--no-edit")
        real, left = shared_main.push, [self.other_claims]

        def push(*args):
            if left:
                left.pop()()
            return real(*args)

        with patch.object(shared_main, "push", push):
            self.works(self.launch(self.a))
        self.assertEqual(*self.tips())
        self.assertEqual((self.a / "backlog/same.txt").read_text(), "both\n")
        self.assertEqual(self.subjects().count(CLAIM), 1)
        self.assertFalse(bench.exists())

    def test_a_resolved_conflict_is_not_lost_when_another_clone_has_the_task(self):
        self.other_pushes("theirs", backlog__same="theirs\n")
        self.commit(self.a, "mine", backlog__same="mine\n")
        self.stops(self.launch(self.a))
        bench = self.a.parent / ".ravdo-worktrees/a/board-rv-8"
        self.write(bench, "backlog/same.txt", "both\n")
        git(bench, "add", "backlog/same.txt")
        git(bench, "commit", "-q", "--no-edit")
        self.works(self.launch(self.b))
        said = self.stops(self.launch(self.a))
        self.assertIn("coordinator b", said)
        self.assertIn(f"worker commit {TASK}` shares the merge you resolved", said)
        self.works(self.run_in(self.a, "commit", TASK))
        self.assertEqual(*self.tips())
        self.assertEqual(git(self.remote, "show", "main:backlog/same.txt"), "both")

    def test_a_task_whose_id_another_clone_pushed_is_launched_under_its_new_one(self):
        for clone, title in ((self.b, "Theirs"), (self.a, "Ours")):
            name = f"backlog/tasks/rv-9 - CORE-009-{title}.md"
            self.write(clone, name, tasks.backlog_task(9, f"[CORE-009] {title}"))
            self.commit(clone, f"Add {title}")
        git(self.b, "push", "-q")
        before = self.head(self.remote)
        start = ("slice", "claude", "opus", "medium", "none", "n")
        self.assertIn("yours becomes RV-10", self.stops(self.run_in(self.a, "launch", "9", *start)))
        self.assertEqual((self.fakes[self.a].calls, self.head(self.remote)), ([], before))
        shared_by_commit = self.works(self.run_in(self.a, "commit", "RV-9"))
        self.assertIn("renumbered: RV-9 -> RV-10", shared_by_commit)
        self.assertEqual(*self.tips())
        self.works(self.run_in(self.a, "launch", "10", *start))
        self.assertEqual(self.subjects()[0], "Claim RV-10 for rv10")
        titles = {
            n: worker_common.fetch_task(config.load(self.a), f"RV-{n}")["title"] for n in (9, 10)
        }
        self.assertEqual(titles, {9: "[CORE-009] Theirs", 10: "[CORE-010] Ours"})


@support.slow
class FailedStartTest(ClaimBase):
    """AC 2."""

    def failed(self, how: str = "late") -> str:
        self.fakes[self.a].broken = how
        said = self.stops(self.launch(self.a))
        self.fakes[self.a].broken = ""
        self.assertEqual(self.subjects()[0], CLAIM)
        self.assertEqual(self.status(self.a), "In Progress")
        return said

    def test_the_same_clone_resumes_once_without_a_second_claim(self):
        said = self.failed()
        self.assertIn("resume with: .ravdo/ravdo worker resume 8 claude opus medium none n", said)
        self.works(self.resume(self.a))
        self.assertEqual(self.fakes[self.a].calls, ["launch", "resume"])
        self.assertEqual(self.subjects().count(CLAIM), 1)
        self.assertIn("delivered", self.stops(self.resume(self.a)))
        self.assertEqual(self.fakes[self.a].calls, ["launch", "resume"])

    def test_another_clone_cannot_resume_it(self):
        self.failed()
        git(self.b, "worktree", "add", "-qb", land.BRANCH, str(self.fakes[self.b].wt), "main")
        settings = self.fakes[self.b].wt / worker_launch.CLAUDE_PERMISSIONS
        settings.parent.mkdir()
        settings.write_text("{}")
        self.assertIn("coordinator a", self.stops(self.resume(self.b)))
        self.assertEqual(self.fakes[self.b].calls, [])

    def test_without_a_worktree_the_same_launch_goes_on(self):
        said = self.failed("early")
        self.assertNotIn("resume with", said)
        self.assertIn("launch it again", said)
        self.works(self.launch(self.a))
        self.assertEqual(self.subjects().count(CLAIM), 1)

    def test_a_second_launch_does_not_offer_to_release_a_running_workers_claim(self):
        self.works(self.launch(self.a))
        self.fakes[self.a].broken = "early"
        said = self.stops(self.launch(self.a))
        self.assertIn("already has a worker here: rv8", said)
        self.assertNotIn("release it with", said)

    def test_after_the_worktree_was_removed_a_failed_start_can_be_resumed_again(self):
        self.works(self.launch(self.a))
        git(self.a, "worktree", "remove", "--force", str(self.fakes[self.a].wt))
        git(self.a, "branch", "-qD", land.BRANCH)
        self.assertIn("resume with", self.failed())
        self.works(self.resume(self.a))
        self.assertEqual(self.subjects().count(CLAIM), 1)

    def test_a_released_task_can_be_claimed_by_the_other_clone(self):
        said = self.failed("early")
        self.release(self.a, said)
        self.assertEqual(*self.tips())
        self.works(self.launch(self.b))
        self.assertIn("coordinator b", self.stops(self.launch(self.a)))
        self.assertEqual(self.fakes[self.a].calls, ["launch"])

    def test_a_note_of_an_older_claim_owns_nothing(self):
        """b released a's claim by hand and has the task now; a's note is still there."""
        self.failed("early")
        git(self.b, "pull", "-q")
        path = self.b / shared.TASK_FILE
        path.write_text(path.read_text().replace("In Progress", "To Do"))
        self.works(self.run_in(self.b, "commit", TASK))
        self.works(self.launch(self.b))
        self.assertIn("coordinator b", self.stops(self.launch(self.a)))


@support.slow
class CommitTest(ClaimBase):
    def edit(self) -> None:
        self.write(self.a, "backlog/note.md", "n\n")

    def test_commit_merges_what_the_other_clone_pushed_and_pushes(self):
        self.other_lands_code()()
        self.edit()
        self.works(self.run_in(self.a, "commit", TASK))
        self.assertEqual(*self.tips())
        self.assertLessEqual({"backlog/note.md", "other1.txt"}, self.on_remote())

    def test_a_commit_that_was_not_pushed_is_pushed_by_the_next_run(self):
        self.edit()
        away = self.remote.with_name("gone.git")
        self.remote.rename(away)
        self.assertIn("cannot fetch", self.stops(self.run_in(self.a, "commit", TASK)))
        away.rename(self.remote)
        self.works(self.run_in(self.a, "commit", TASK))
        self.assertIn("backlog/note.md", self.on_remote())

    def test_an_edit_outside_the_board_is_still_named_after_the_push(self):
        self.edit()
        self.write(self.a, "state.txt", "GOOD too\n")
        self.assertIn("not clean", self.stops(self.run_in(self.a, "commit", TASK)))
        self.assertIn("backlog/note.md", self.on_remote())

    def test_another_branch_is_refused_before_the_commit(self):
        self.edit()
        git(self.a, "checkout", "-qb", "side")
        self.assertIn("no longer on main", self.stops(self.run_in(self.a, "commit", TASK)))
        self.assertEqual(self.head(self.a), self.start)

    def test_finish_of_a_claimed_task_lands(self):
        self.works(self.launch(self.a))
        self.wt = self.fakes[self.a].wt
        self.commit(self.wt, "work", more="x\n")
        stop = patch.object(worker_finish, "worker_launcher", return_value=self.fakes[self.a])
        ended = patch.object(worker_finish, "exit_agent", return_value="")
        with self.stubbed(), stop, ended:
            self.ok()
        self.assertEqual(*self.tips())
        self.assertIn("more.txt", self.on_remote())


if __name__ == "__main__":
    unittest.main()
