"""`[policy] shared_main` with a separate workflow repository: two clones of both (RV-414).

Coordinators a and b each have a clone of the code and one of the workflow. The project's own
commands and the full check are a stub; the launcher is a fake that makes the worktree. Everything
git does is real, and what the code's remote holds is searched for words of the workflow.
"""

import contextlib
import io
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

import support
import test_renumber_tasks as tasks
import test_worker_land as land
import test_worker_shared_claim as claims
import test_worker_shared_finish as shared
import test_worker_shared_ids as ids
from ravdo import (
    board,
    config,
    launcher,
    records,
    shared_main,
    worker,
    worker_common,
    worker_finish,
    worker_launch,
    worker_linked,
    worker_sandbox,
)

git = support.git
CODE = {"state.txt": "GOOD\n", ".gitignore": "reports/\n*.local.*\n"}
FLOW = {name: text for name, text in shared.FILES.items() if name != "state.txt"} | {
    "backlog/tasks/rv-7 - CORE-007-Second-slice.md": tasks.backlog_task(7, "[CORE-007] Second"),
}
WORKFLOW_WORDS = ("rv-", "feat/", "core-", "synthetic slice", "claim", "renumber", "unpushed")


def build(at: Path, flow_files: dict[str, str]) -> None:
    support.two_clones(at / "code", CODE)
    _remote, a, b = support.two_clones(at / "flow", flow_files)
    with contextlib.redirect_stdout(io.StringIO()):
        records.main(["sync"], config.load(a), "RV")
    git(a, "add", "-A")
    git(a, "commit", "-qm", "index")
    git(a, "push", "-q")
    git(b, "pull", "-q")


class LinkedLauncher(claims.FakeLauncher):
    """Also ends a worker, and keeps what the workflow's remote knew when one was started."""

    def __init__(self, root: Path, flow: Path):
        super().__init__(root)
        self.flow = flow
        self.flow_subject = ""

    def capabilities(self) -> dict:
        return {"verbs": ["capabilities", "launch", "resume", "stop"]}

    def call(self, verb: str, payload: dict) -> dict:
        if verb == "stop":
            return {"resource": ""}
        self.flow_subject = git(self.flow, "log", "-1", "--format=%s", "main")
        return super().call(verb, payload)


class LinkedBase(shared.SharedBase):
    """`root` and `other` are the code clones, `flow` and `other_flow` the workflow clones."""

    files = FLOW
    board = "backlog-md"

    def project(self, name: str) -> None:
        at = self.tmp / name
        made = support.template(("linked", self.board), lambda to: build(to, self.files))
        shutil.copytree(made, at, symlinks=True)
        self.remote, self.root, self.other = (at / "code" / n for n in ("remote.git", "a", "b"))
        self.flow_remote, self.flow, self.other_flow = (
            at / "flow" / n for n in ("remote.git", "a", "b")
        )
        for clone in (self.root, self.other):
            git(clone, "remote", "set-url", "origin", str(self.remote))
        for clone in (self.flow, self.other_flow):
            git(clone, "remote", "set-url", "origin", str(self.flow_remote))
        self.start, self.flow_start = self.head(self.root), self.head(self.flow)
        self.fakes = {
            code: LinkedLauncher(code, self.flow_remote) for code in (self.root, self.other)
        }
        self.bench = at / "code/.ravdo-worktrees/a/finish-rv-8"
        self.board_bench = at / "flow/.ravdo-worktrees/a/board-rv-8"
        for owner, attribute, value in (
            (launcher, "resolve", lambda cfg, *_: self.fakes[cfg.root]),
            (worker_sandbox, "mode", lambda *_: "off"),
        ):
            patcher = patch.object(owner, attribute, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def cfg(self, code: Path) -> config.Config:
        return config.load(code, self.flow if code == self.root else self.other_flow)

    def run_in(self, code: Path, *args: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = worker.main(self.cfg(code), list(args))
        return rc, out.getvalue(), err.getvalue()

    def run_finish(self, *args) -> tuple[int, str, str]:
        return self.run_in(self.root, "finish", *(args or ("RV-8",)))

    def works(self, code: Path, *args: str) -> str:
        rc, out, err = self.run_in(code, *args)
        self.assertEqual(rc, 0, out + err)
        return out + err

    def stops(self, code: Path, *args: str) -> str:
        rc, out, err = self.run_in(code, *args)
        self.assertEqual(rc, 1, out + err)
        return out + err

    def launch_line(self, number: int = 8) -> tuple[str, ...]:
        return ("launch", str(number), "slice", "claude", "opus", "medium", "none", "n")

    def with_worker(self, code: Path, number: int, **files: str) -> Path:
        """A finished worker on the task, as a launch leaves it."""
        at = self.fakes[code].wt
        git(code, "worktree", "add", "-qb", f"feat/rv-{number}-slice", str(at), "main")
        self.commit(at, "Add the work", **files)
        return at

    def flow_tips(self) -> tuple[str, str]:
        return git(self.flow_remote, "rev-parse", "main"), git(self.flow, "rev-parse", "main")

    def flow_subjects(self) -> list[str]:
        return git(self.flow_remote, "log", "--format=%s", "main").splitlines()

    def flow_names(self) -> set[str]:
        return set(git(self.flow_remote, "ls-tree", "-r", "--name-only", "main").splitlines())

    def other_flow_pushes(self, message: str, **files: str) -> None:
        git(self.other_flow, "pull", "-q", "--no-rebase", "--no-edit")
        self.commit(self.other_flow, message, **files)
        git(self.other_flow, "push", "-q")

    def add_task(self, flow: Path, number: int, title: str) -> None:
        name = f"backlog/tasks/rv-{number} - {tasks.slug(title)}.md"
        self.write(flow, name, tasks.backlog_task(number, title))
        self.commit(flow, f"Add {title}")

    def task_text(self, number: int) -> str:
        return worker_common.fetch_task(self.cfg(self.root), f"RV-{number}")["body"]

    def flow_hook(self, script: str) -> Path:
        no_pause = patch.object(shared_main, "REFUSED_PAUSES", ())
        no_pause.start()
        self.addCleanup(no_pause.stop)
        path = self.flow_remote / "hooks/pre-receive"
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"#!/bin/sh\n{script}\n")
        path.chmod(0o755)
        return path

    def before_flow_push(self, *moves):
        """Each push to the workflow's remote comes after the next of `moves`."""
        real, left = shared_main.push, list(moves)

        def push(where, base, commit):
            if where.is_relative_to(self.board_bench.parent) and left:
                left.pop(0)()
            return real(where, base, commit)

        return patch.object(shared_main, "push", push)

    def assert_code_is_silent(self) -> None:
        """Messages, authors, refs, file names and contents on the code's remote."""
        said = git(self.remote, "log", "--all", "-p", "--format=%B%n%an%n%D").lower()
        said += git(self.remote, "for-each-ref").lower()
        self.assertIn("merge finished work", said)
        for word in WORKFLOW_WORDS:
            self.assertNotIn(word, said)

    def assert_both_landed(self, *flow_files: str) -> None:
        self.assertEqual(*self.tips())
        self.assertEqual(*self.flow_tips())
        self.assertIn("more.txt", self.on_remote())
        self.assertLessEqual(set(flow_files), self.flow_names())
        self.assertEqual(self.flow_subjects().count("Close out RV-8: board and records"), 1)
        self.assertEqual(self.task_text(8).count("Shipped in code commit "), 1)
        for clone in (self.root, self.flow):
            self.assertEqual(git(clone, "status", "--porcelain"), "")
            self.assertEqual(len(git(clone, "worktree", "list").splitlines()), 1)
        self.assertIsNone(worker_linked.load(self.cfg(self.root), "RV-8"))
        self.assert_code_is_silent()

    def assert_nothing_moved(self) -> None:
        self.assertEqual(self.tips(), (self.start, self.start))
        self.assertEqual(self.flow_tips(), (self.flow_start, self.flow_start))


class WaveTest(LinkedBase):
    def test_two_clones_claim_and_finish_at_once_and_both_land_in_both_repositories(self):
        """AC 1 and 3. Each has also made a task RV-9 that the other cannot know of."""
        for code, number in ((self.root, 8), (self.other, 7)):
            self.works(code, *self.launch_line(number))
            self.assertEqual(self.fakes[code].flow_subject, f"Claim RV-{number} for rv{number}")
        self.commit(self.fakes[self.root].wt, "Add the work", more="x\n")
        self.commit(self.fakes[self.other].wt, "Add other work", second="y\n")
        self.add_task(self.flow, 9, "[CORE-009] Ours")
        self.add_task(self.other_flow, 9, "[CORE-009] Theirs")

        def other_finishes() -> None:
            with self.stubbed():
                self.works(self.other, "finish", "RV-7")

        with self.stubbed(other_finishes):
            said = self.ok()
        self.assertIn("renumbered: RV-9 -> RV-10", said)
        self.assert_both_landed()
        self.assertLessEqual({"more.txt", "second.txt"}, self.on_remote())
        self.assertIn("Close out RV-7: board and records", self.flow_subjects())
        self.assertIn("Shipped in code commit ", self.task_text(7))
        found = board.load(config.load(self.flow))
        titles = {number: found[f"RV-{number}"]["title"] for number in (9, 10)}
        self.assertEqual(titles, {9: "[CORE-009] Theirs", 10: "[CORE-010] Ours"})
        told = git(self.flow_remote, "log", "--format=%B", "main")
        for line in ("Claim-Id: ", "Renumbered: RV-9 -> RV-10"):
            self.assertIn(line, told)

    @support.slow
    def test_of_two_claims_at_once_one_starts_and_the_other_names_the_owner(self):
        with self.before_flow_push(lambda: self.works(self.other, *self.launch_line())):
            said = self.stops(self.root, *self.launch_line())
        self.assertIn("claimed by coordinator b", said)
        self.assertEqual(self.fakes[self.root].calls, [])
        self.assertEqual(self.fakes[self.other].calls, ["launch"])
        self.assertEqual(self.flow_subjects().count(claims.CLAIM), 1)
        self.assertEqual(git(self.flow, "rev-parse", "main"), self.flow_start)
        self.assertEqual(self.tips(), (self.start, self.start))


class FinishBase(LinkedBase):
    def setUp(self):
        super().setUp()
        self.wt = self.with_worker(self.root, 8, more="x\n")


@support.slow
class FinishTest(FinishBase):
    def setUp(self):
        super().setUp()
        self.write(self.flow, "backlog/new.md", "n\n")

    def test_a_workflow_push_that_comes_too_late_is_merged_and_made_again(self):
        """AC 2, by the same run."""
        moves = [
            lambda n=n: self.other_flow_pushes("edit", **{f"backlog__o{n}": "x\n"}) for n in "12"
        ]
        with self.stubbed(), self.before_flow_push(*moves):
            self.assertEqual(self.ok().count("pushed main first"), 2)
        self.assertEqual(self.full_checks(), 1)
        self.assert_both_landed("backlog/new.md", "backlog/o1.txt", "backlog/o2.txt")

    def test_a_refused_workflow_push_is_completed_by_a_second_run_without_a_pull(self):
        """AC 2, by running finish again."""
        hook = self.flow_hook("echo no entry; exit 1")
        with self.stubbed():
            self.assertIn("no entry", self.refused())
        self.assertFalse(self.wt.exists())
        self.assertEqual(*self.tips())
        self.assertEqual(self.head(self.flow_remote), self.flow_start)
        hook.unlink()
        self.other_flow_pushes("edit", backlog__other="x\n")
        with self.stubbed():
            self.ok()
        self.assertEqual(self.full_checks(), 0)
        self.assert_both_landed("backlog/new.md", "backlog/other.txt")

    def test_a_stop_right_after_each_push_is_completed(self):
        class Killed(BaseException):
            pass

        real = shared_main.push
        for stop_at in (1, 2):
            with self.subTest(push=stop_at):
                self.project(f"stop{stop_at}")
                self.wt = self.with_worker(self.root, 8, more="x\n")
                self.write(self.flow, "backlog/new.md", "n\n")
                made = []

                def push(*args, made=made, stop_at=stop_at):
                    done = real(*args)
                    made.append(args)
                    if len(made) == stop_at:
                        raise Killed
                    return done

                with self.stubbed(), patch.object(shared_main, "push", push):
                    self.assertRaises(Killed, self.run_finish)
                self.assertEqual("backlog/new.md" in self.flow_names(), stop_at == 2)
                with self.stubbed():
                    self.ok()
                self.assert_both_landed("backlog/new.md")

    def test_a_conflict_on_the_board_is_resolved_beside_the_workflow(self):
        self.commit(self.flow, "mine", backlog__same="mine\n")
        self.other_flow_pushes("theirs", backlog__same="theirs\n")
        with self.stubbed():
            said = self.refused()
        self.assertIn("backlog/same.txt", said)
        self.assertIn(str(self.board_bench), said)
        self.commit(self.board_bench, "Merge both", backlog__same="both\n")
        with self.stubbed():
            self.ok()
        self.assert_both_landed("backlog/new.md")
        self.assertEqual((self.flow / "backlog/same.txt").read_text(), "both\n")

    def test_no_code_lands_when_the_workflow_cannot_be_shared(self):
        away = self.flow_remote.with_name("gone.git")
        self.flow_remote.rename(away)
        with self.stubbed():
            self.assertIn("cannot fetch main", self.refused())
        away.rename(self.flow_remote)
        git(self.flow, "checkout", "-qb", "side")
        with self.stubbed():
            said = self.refused()
        self.assertIn(f"{self.flow} is no longer on main", said)
        git(self.flow, "checkout", "-q", "main")
        self.assertEqual(self.full_checks(), 0)
        self.assert_nothing_moved()
        self.assertTrue(self.wt.exists())

    def test_the_workflow_files_that_the_check_ran_with_go_along(self):
        self.commit(self.flow, "Write down the vision", docs__product__vision="v\n")
        with self.stubbed():
            self.ok()
        self.assert_both_landed("backlog/new.md", "docs/product/vision.txt")

    def test_workflow_files_committed_after_the_check_are_not_pushed(self):
        real = worker_finish.keep_handoff

        def keep(*args):
            self.commit(self.flow, "late", docs__late="x\n")
            return real(*args)

        with self.stubbed(), patch.object(worker_finish, "keep_handoff", keep):
            self.assertIn("docs/late.txt", self.refused())
        self.assertEqual(self.head(self.flow_remote), self.flow_start)

    def test_the_base_branch_setting_is_the_codes(self):
        for clone in (self.root, self.other):
            git(clone, "branch", "-m", "main", "trunk")
        git(self.root, "push", "-q", "-u", "origin", "trunk")
        text = (self.flow / "ravdo.toml").read_text()
        policy = '[policy]\nbase_branch = "trunk"\n'
        self.write(self.flow, "ravdo.toml", text.replace("[policy]\n", policy))
        git(self.flow, "commit", "-qam", "Name the base branch")
        with self.stubbed():
            self.ok()
        self.assertEqual(*self.flow_tips())
        self.assertIn("more.txt", git(self.remote, "ls-tree", "--name-only", "trunk"))
        self.assertEqual(self.head(self.remote), self.start)


@support.slow
class FlatFilesTest(FinishBase):
    """Two tasks with one file name, which are set aside in a commit that names them."""

    files, board = {k: v for k, v in ids.FLAT.items() if k != "state.txt"}, "flat-files"

    def test_a_clash_of_files_is_settled_in_the_workflow_only(self):
        for flow, title in ((self.other_flow, "Theirs"), (self.flow, "Ours")):
            text = tasks.flat_task(9, f"[CORE-009] {title}")
            self.write(flow, "board/tasks/RV-9.json", text)
            self.commit(flow, f"Add {title}")
        git(self.other_flow, "push", "-q")
        with self.stubbed():
            self.assertIn("renumbered: RV-9 -> RV-10", self.ok())
        self.assert_both_landed("board/tasks/RV-9.json", "board/tasks/RV-10.json")


@support.slow
class LaunchAndCommitTest(LinkedBase):
    def test_what_lies_in_the_code_checkout_does_not_stop_a_claim(self):
        self.write(self.root, "state.txt", "half done\n")
        self.write(self.root, "notes.txt", "someone@corp.test\n")  # privacy-ok
        self.write(self.root, "key.local.txt", "x\n")
        self.write(self.root, "reports/old-handoff.md", "word " * 5000)
        said = self.works(self.root, *self.launch_line())
        self.assertNotIn("key.local.txt", said)
        self.assertEqual(*self.flow_tips())
        self.assertEqual(self.flow_subjects()[0], claims.CLAIM)

    def test_only_the_clone_that_claimed_can_resume_a_failed_start(self):
        self.fakes[self.root].broken = "late"
        self.assertIn("resume with: ", self.stops(self.root, *self.launch_line()))
        again = ("resume", "8", "claude", "opus", "medium", "none", "n")
        at = self.with_worker(self.other, 8, more="x\n")
        self.write(at, worker_launch.CLAUDE_PERMISSIONS, "{}")
        self.assertIn("coordinator a", self.stops(self.other, *again))
        self.works(self.root, *again)
        self.assertEqual(self.fakes[self.root].calls, ["launch", "resume"])
        self.assertEqual(self.flow_subjects().count(claims.CLAIM), 1)

    def test_unpushed_work_that_no_check_has_seen_stops_the_launch(self):
        made = self.commit(self.flow, "settings", docs__process="x\n")
        self.assertIn("docs/process.txt", self.stops(self.root, *self.launch_line()))
        git(self.flow, "push", "-q")
        self.commit(self.root, "code", unchecked="x\n")
        said = self.stops(self.root, *self.launch_line())
        self.assertIn(f"{self.root} has commits that are not pushed", said)
        self.assertEqual(self.fakes[self.root].calls, [])
        self.assertEqual(self.flow_tips(), (made, made))

    def test_commit_shares_the_board_after_what_the_other_clone_pushed(self):
        self.other_flow_pushes("edit", backlog__other="x\n")
        self.write(self.flow, "backlog/note.md", "n\n")
        self.works(self.root, "commit", "RV-8")
        self.assertEqual(*self.flow_tips())
        self.assertLessEqual({"backlog/note.md", "backlog/other.txt"}, self.flow_names())
        self.assertEqual(self.tips(), (self.start, self.start))

    def test_after_a_merge_by_hand_the_board_waits_for_the_push_of_the_code(self):
        self.with_worker(self.root, 8, more="x\n")
        git(self.root, "merge", "-q", *worker_linked.MERGE[1:], land.BRANCH)
        with self.stubbed():
            self.assertIn("push the code first", self.works(self.root, "close", "RV-8"))
        self.assertIn("has commits that are not pushed", self.stops(self.root, "commit", "RV-8"))
        self.assertEqual(self.head(self.flow_remote), self.flow_start)
        git(self.root, "push", "-q")
        self.works(self.root, "commit", "RV-8")
        self.assert_both_landed()


@support.slow
class LaunchBringsTheCodeTest(LinkedBase):
    """`worker launch` first moves the code checkout to its remote's base branch (RV-416)."""

    def other_code_pushes(self, **files: str) -> str:
        git(self.other, "pull", "-q", "--ff-only")
        made = self.commit(self.other, "Add other work", **files)
        git(self.other, "push", "-q")
        return made

    def assert_starts_on(self, commit: str) -> None:
        self.assertEqual(self.head(self.fakes[self.root].wt), commit)
        self.assertEqual(self.tips(), (commit, commit))
        self.assertEqual(self.flow_subjects()[0], claims.CLAIM)

    def assert_stops_before_the_claim(self, *told: str) -> None:
        code, flow = git(self.root, "rev-parse", "main"), self.flow_tips()
        said = self.stops(self.root, *self.launch_line())
        apart = ("ok: ", "ravdo: worker: launching without the OS sandbox")
        errors = [line for line in said.splitlines() if not line.startswith(apart)]
        self.assertEqual(len(errors), 1, said)
        for words in (str(self.root), *told):
            self.assertIn(words, errors[0])
        self.assertEqual(self.fakes[self.root].calls, [])
        self.assertEqual(git(self.root, "rev-parse", "main"), code)
        self.assertEqual(self.flow_tips(), flow)
        self.assertFalse((self.root / "reports/claims/rv-8.json").exists())

    def test_the_worker_has_the_code_that_another_clone_finished(self):
        self.works(self.other, *self.launch_line(7))
        self.commit(self.fakes[self.other].wt, "Add other work", second="y\n")
        with self.stubbed():
            self.works(self.other, "finish", "RV-7")
        landed = self.head(self.remote)
        self.assertNotEqual(landed, self.start)
        said = self.works(self.root, *self.launch_line())
        self.assertIn(f"ok: move main in {self.root} to {landed[:12]}", said)
        self.assert_starts_on(landed)
        self.assertTrue((self.fakes[self.root].wt / "second.txt").is_file())
        self.assert_code_is_silent()

    def test_code_pushed_while_the_claim_is_made_again_comes_along(self):
        def other_lands() -> None:
            self.other_code_pushes(second="y\n")
            self.other_flow_pushes("edit", backlog__other="x\n")

        with self.before_flow_push(other_lands):
            self.works(self.root, *self.launch_line())
        self.assertIn("second.txt", self.on_remote())
        self.assert_starts_on(self.head(self.remote))

    def test_a_second_launch_after_a_failed_one_brings_newer_code(self):
        self.fakes[self.root].broken = "early"
        self.stops(self.root, *self.launch_line())
        newest = self.other_code_pushes(second="y\n")
        self.fakes[self.root].broken = ""
        self.works(self.root, *self.launch_line())
        self.assert_starts_on(newest)

    def test_edits_that_are_not_in_the_way_stay(self):
        self.write(self.root, "state.txt", "half done\n")
        self.write(self.root, "notes.txt", "mine\n")
        newest = self.other_code_pushes(second="y\n")
        self.works(self.root, *self.launch_line())
        self.assert_starts_on(newest)
        self.assertEqual((self.root / "state.txt").read_text(), "half done\n")
        self.assertEqual((self.root / "notes.txt").read_text(), "mine\n")

    def test_an_edited_file_in_the_way_stops_it_and_stays(self):
        git(self.root, "config", "merge.autoStash", "true")
        self.other_code_pushes(state="NEW\n")
        self.write(self.root, "state.txt", "mine\n")
        self.assert_stops_before_the_claim("state.txt")
        self.assertEqual((self.root / "state.txt").read_text(), "mine\n")

    def test_an_untracked_file_in_the_way_stops_it_and_stays(self):
        self.other_code_pushes(second="y\n")
        self.write(self.root, "second.txt", "mine\n")
        self.assert_stops_before_the_claim("second.txt")
        self.assertEqual((self.root / "second.txt").read_text(), "mine\n")

    def test_an_ignored_file_in_the_way_stops_it_and_stays(self):
        self.write(self.other, "key.local.txt", "theirs\n")
        git(self.other, "add", "-f", "key.local.txt")
        git(self.other, "commit", "-qm", "Add a key file")
        git(self.other, "push", "-q")
        self.write(self.root, "key.local.txt", "mine\n")
        self.assert_stops_before_the_claim("key.local.txt")
        self.assertEqual((self.root / "key.local.txt").read_text(), "mine\n")

    def test_another_branch_checked_out_stops_it_only_when_there_is_newer_code(self):
        git(self.root, "checkout", "-qb", "side")
        self.other_code_pushes(second="y\n")
        self.assert_stops_before_the_claim("is not on main")
        git(self.root, "fetch", "-q", "origin", "main:main")
        self.works(self.root, *self.launch_line())
        self.assertEqual(self.head(self.fakes[self.root].wt), self.head(self.remote))

    def test_a_remote_that_lost_commits_stops_it(self):
        self.other_code_pushes(second="y\n")
        git(self.root, "pull", "-q", "--ff-only")
        git(self.other, "reset", "-q", "--hard", self.start)
        self.commit(self.other, "Instead", third="z\n")
        git(self.other, "push", "-q", "--force")
        self.assert_stops_before_the_claim("has commits that", "fast-forward")

    def test_unpushed_code_beside_newer_code_stops_it(self):
        self.other_code_pushes(second="y\n")
        self.commit(self.root, "code", unchecked="x\n")
        self.assert_stops_before_the_claim("has commits that are not pushed")

    def test_a_silent_code_remote_stops_it(self):
        self.remote.rename(self.remote.with_name("gone.git"))
        self.assert_stops_before_the_claim("cannot fetch main")

    def test_a_task_that_another_clone_has_leaves_the_code_alone(self):
        self.works(self.other, *self.launch_line())
        self.other_code_pushes(second="y\n")
        self.assertIn("claimed by coordinator b", self.stops(self.root, *self.launch_line()))
        self.assertEqual(git(self.root, "rev-parse", "main"), self.start)

    def test_resume_leaves_the_code_alone(self):
        self.fakes[self.root].broken = "late"
        self.stops(self.root, *self.launch_line())
        self.other_code_pushes(second="y\n")
        self.works(self.root, "resume", "8", "claude", "opus", "medium", "none", "n")
        self.assertEqual(self.fakes[self.root].calls, ["launch", "resume"])
        self.assertEqual(git(self.root, "rev-parse", "main"), self.start)


if __name__ == "__main__":
    unittest.main()
