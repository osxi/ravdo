"""`[policy] shared_main` when two coordinators really act at once, in both layouts (RV-415).

The other test_worker_shared_* modules run one command to its end inside a step of another. Here
each coordinator is a process of its own, and the first push of each to a remote waits until the
other's is due too: both were built on the same commit, both are on their way, and git picks the
winner. So the assertions are about what the remotes hold and never about who won.

The full check is a stub that notes what it was run on.
"""

import contextlib
import faulthandler
import io
import multiprocessing
import sys
import traceback
import unittest
from collections import Counter
from pathlib import Path
from typing import NamedTuple
from unittest.mock import patch

import support
import test_renumber_tasks as tasks
import test_worker_shared_claim as claims
import test_worker_shared_finish as shared
import test_worker_shared_linked as linked
from ravdo import config, records, shared_main, worker_finish

git = support.git
MEET_SECONDS = 30
STACK_SECONDS = 60
END_SECONDS = 90
BOARD = ("backlog/", "docs/records/")
SECOND_TASK = "backlog/tasks/rv-7 - CORE-007-Second-slice.md"
SLOW_REMOTE = '#!/bin/sh\ntest "$1" != prepared || sleep 0.5\n'


class Ran(NamedTuple):
    """What one coordinator's command did: `pushes` are (remote, taken) in order, `checked` maps
    each commit that got the full check to its code."""

    code: int
    said: str
    pushes: list[tuple[str, bool]]
    checked: dict[str, frozenset[str]]
    launcher_calls: list[str]


def code_in(where: Path, commit: str) -> frozenset[str]:
    """The files of a commit with their contents' ids, without the board and the records."""
    listed = git(where, "ls-tree", "-r", commit).splitlines()
    return frozenset(line for line in listed if not line.partition("\t")[2].startswith(BOARD))


class Races:
    """`root` and `other` are the code clones. A subclass says where their boards are."""

    boards: dict[Path, Path]
    board_remote: Path

    def coordinator(self, clone: Path, args: tuple[str, ...], gates: dict, answer) -> None:
        faulthandler.dump_traceback_later(STACK_SECONDS, file=sys.__stderr__)
        real, pushes, checked = shared_main.push, [], {}

        def push(where: Path, base: str, commit: str) -> bool:
            remote = git(where, "remote", "get-url", "origin")
            if remote not in dict(pushes):
                gates[remote].wait(MEET_SECONDS)
            pushes.append((remote, False))
            pushes[-1] = remote, real(where, base, commit)
            return pushes[-1][1]

        def cli(cfg: config.Config, *command: str) -> int:
            if command == ("check", "--full"):
                checked[git(cfg.root, "rev-parse", "HEAD")] = code_in(cfg.root, "HEAD")
            return 0

        try:
            with (
                patch.object(shared_main, "push", push),
                patch.object(worker_finish, "run_cli", cli),
            ):
                code, out, err = self.run_in(clone, *args)
        except Exception:
            code, out, err = -1, "", traceback.format_exc()
        answer.send(Ran(code, out + err, pushes, checked, self.fakes[clone].calls))

    def at_once(self, commands: dict[Path, tuple[str, ...]]) -> dict[Path, Ran]:
        """Run each clone's command in a process of its own; their first pushes collide."""
        fork = multiprocessing.get_context("fork")
        remotes = {str(self.remote), str(self.board_remote)}
        gates = {remote: fork.Barrier(len(commands)) for remote in remotes}
        started = {}
        for clone, args in commands.items():
            ours, theirs = fork.Pipe(duplex=False)
            process = fork.Process(target=self.coordinator, args=(clone, args, gates, theirs))
            process.start()
            theirs.close()
            self.addCleanup(ours.close)
            self.addCleanup(process.join)
            self.addCleanup(process.kill)
            started[clone] = ours
        ran = {}
        for clone, answer in started.items():
            self.assertTrue(answer.poll(END_SECONDS), f"{clone.name} does not end: {ran}")
            ran[clone] = answer.recv()
        return ran

    def keep_every_tip(self) -> None:
        for remote in {self.remote, self.board_remote}:
            git(remote, "config", "core.logAllRefUpdates", "true")

    def tips_of(self, remote: Path) -> list[str]:
        """Every commit that the race put on the remote's branch, the oldest first."""
        return git(remote, "log", "-g", "--format=%H", "main").splitlines()[::-1]

    def create(self, clone: Path, whose: str) -> None:
        """A task and a record, under the ids that the other clone gives its own."""
        board, title = self.boards[clone], f"[CORE-009] Of {whose}"
        name = f"backlog/tasks/rv-9 - {tasks.slug(title)}.md"
        self.write(board, name, tasks.backlog_task(9, title))
        with contextlib.redirect_stdout(io.StringIO()):
            records.new("cdr", f"Of {whose}", config.load(board))
        self.commit(board, f"Create for {whose}")

    def create_in_both(self) -> None:
        for clone in (self.root, self.other):
            self.create(clone, clone.name)

    def on_board(self, folder: str) -> dict[str, str]:
        """The files of a folder on the board's remote, with their text."""
        listed = git(self.board_remote, "ls-tree", "--name-only", "main", f"{folder}/")
        shown = (line.strip('"') for line in listed.splitlines())
        return {name: git(self.board_remote, "show", f"main:{name}") for name in shown}

    def subjects_on(self, remote: Path) -> Counter:
        return Counter(git(remote, "log", "--format=%s", "main").splitlines())

    def assert_collided(self, ran: dict[Path, Ran], remote: Path) -> None:
        """Of the two first pushes the remote took one, and it never lost a commit it had."""
        first = [next(taken for to, taken in r.pushes if to == str(remote)) for r in ran.values()]
        self.assertEqual(sorted(first), [False, True], ran)
        tips = self.tips_of(remote)
        for older, newer in zip(tips, tips[1:], strict=False):
            git(remote, "merge-base", "--is-ancestor", older, newer)

    def assert_every_id_is_given_once(self) -> None:
        """Both tasks and both records are there, each under an id of its own."""
        found = {}
        for text in self.on_board("backlog/tasks").values():
            facts = dict(line.partition(": ")[::2] for line in text.splitlines()[1:4])
            found.setdefault(facts["id"], []).append(facts["title"].strip("'"))
        made = {i: titles for i, titles in found.items() if i not in ("RV-7", "RV-8")}
        self.assertEqual(sorted(made), ["RV-10", "RV-9"], made)
        titles = [title.partition("] ")[::2] for both in made.values() for title in both]
        self.assertEqual(sorted(roadmap for roadmap, _ in titles), ["[CORE-009", "[CORE-010"])
        self.assertEqual(sorted(whose for _, whose in titles), ["Of a", "Of b"])
        decided = self.on_board("docs/records/cdr")
        numbers = sorted(Path(name).name.partition("-of-")[::2] for name in decided)
        self.assertEqual([number for number, _ in numbers], ["0001", "0002"], decided)
        self.assertEqual({whose for _, whose in numbers}, {"a.md", "b.md"})
        for name, text in decided.items():
            self.assertIn(f"CDR-{Path(name).name[:4]}: Of ", text)


class FinishRace(Races):
    """AC 1. Each clone has a finished worker, a board edit, and a task and record it just made."""

    def prepare(self) -> dict[Path, tuple[str, ...]]:
        self.keep_every_tip()
        self.create_in_both()
        for clone, number in ((self.root, 8), (self.other, 7)):
            at = self.fakes[clone].wt
            git(clone, "worktree", "add", "-qb", f"feat/rv-{number}-slice", str(at), "main")
            self.commit(at, "Add the work", **{f"slice_{clone.name}": "x\n"})
            self.write(self.boards[clone], f"backlog/{clone.name}.md", "n\n")
        return {self.root: ("finish", "RV-8"), self.other: ("finish", "RV-7")}

    def assert_only_checked_code_landed(self, ran: dict[Path, Ran]) -> None:
        checked = {code for r in ran.values() for code in r.checked.values()}
        tips = self.tips_of(self.remote)
        self.assertGreaterEqual(len(tips), 2)
        for tip in tips:
            self.assertIn(code_in(self.remote, tip), checked, tip)

    def assert_both_finished(self, ran: dict[Path, Ran]) -> None:
        for clone, r in ran.items():
            self.assertEqual(r.code, 0, r.said)
            self.assertFalse(self.fakes[clone].wt.exists())
            self.assertFalse((clone.parent / ".ravdo-worktrees").exists())
            self.assertEqual(list((clone / "reports").rglob("*.json")), [])
        self.assertLessEqual({"slice_a.txt", "slice_b.txt"}, self.on_remote())
        self.assertLessEqual({"backlog/a.md", "backlog/b.md"}, set(self.on_board("backlog")))
        closed = self.subjects_on(self.board_remote)
        for number in (7, 8):
            self.assertEqual(closed[f"Close out RV-{number}: board and records"], 1)
        self.assert_every_id_is_given_once()

    def test_two_finishes_at_once_both_land_and_only_what_passed_the_full_check(self):
        ran = self.at_once(self.prepare())
        self.assert_both_finished(ran)
        for remote in {self.remote, self.board_remote}:
            self.assert_collided(ran, remote)
        self.assert_only_checked_code_landed(ran)
        self.assertEqual(sorted(len(r.checked) for r in ran.values()), [1, 2])


class ClaimRace(Races):
    """AC 2. Both clones made a task and a record, and both launch RV-8."""

    def test_two_launches_at_once_give_one_owner_and_every_id_once(self):
        self.keep_every_tip()
        self.create_in_both()
        line = ("launch", "8", "slice", "claude", "opus", "medium", "none", "n")
        ran = self.at_once({self.root: line, self.other: line})
        self.assert_collided(ran, self.board_remote)
        (owner, won), (loser, lost) = sorted(ran.items(), key=lambda item: item[1].code)
        self.assertEqual((won.code, lost.code), (0, 1), won.said + lost.said)
        self.assertEqual((won.launcher_calls, lost.launcher_calls), (["launch"], []))
        self.assertIn(f"claimed by coordinator {owner.name}", lost.said)
        self.assertFalse(self.fakes[loser].wt.exists())
        self.works_in(loser, "commit", "RV-8")
        claimed = git(self.board_remote, "log", "--format=%an %s", "main").splitlines()
        claimed = [line for line in claimed if claims.CLAIM in line]
        self.assertEqual(claimed, [f"coordinator {owner.name} {claims.CLAIM}"])
        self.assert_every_id_is_given_once()

    def works_in(self, clone: Path, *args: str) -> None:
        code, out, err = self.run_in(clone, *args)
        self.assertEqual(code, 0, out + err)


class OneRepository(claims.ClaimBase):
    files = shared.FILES | {SECOND_TASK: tasks.backlog_task(7, "[CORE-007] Second slice")}

    def project(self, name: str) -> None:
        super().project(name)
        self.boards = {self.root: self.root, self.other: self.other}
        self.board_remote = self.remote
        self.fakes |= {
            clone: linked.LinkedLauncher(clone, self.remote) for clone in (self.root, self.other)
        }


class TwoRepositories(linked.LinkedBase):
    def project(self, name: str) -> None:
        super().project(name)
        self.boards = {self.root: self.flow, self.other: self.other_flow}
        self.board_remote = self.flow_remote


@support.slow
class FinishInOneRepositoryTest(FinishRace, OneRepository):
    def test_a_remote_that_is_slow_to_store_the_first_push_does_not_stop_the_second(self):
        hook = self.remote / "hooks/reference-transaction"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text(SLOW_REMOTE)
        hook.chmod(0o755)
        ran = self.at_once(self.prepare())
        self.assert_both_finished(ran)
        self.assert_collided(ran, self.remote)


@support.slow
class FinishInTwoRepositoriesTest(FinishRace, TwoRepositories):
    def test_two_finishes_at_once_both_land_and_only_what_passed_the_full_check(self):
        super().test_two_finishes_at_once_both_land_and_only_what_passed_the_full_check()
        self.assert_code_is_silent()


@support.slow
class ClaimInOneRepositoryTest(ClaimRace, OneRepository):
    pass


@support.slow
class ClaimInTwoRepositoriesTest(ClaimRace, TwoRepositories):
    pass


if __name__ == "__main__":
    unittest.main()
