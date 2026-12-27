"""The claim of a task that several clones can see (ADR-0012 point 5), with `[policy] shared_main`.

`take` runs before a worker starts. It makes the claim beside the checkout, on top of what the
remote has, and pushes it; a claim that another clone pushed first stops the command before anything
is created here. Two clones give their workers the same name, so the assignee does not say whose a
claim is: the owner is the clone whose note names the newest claim commit. The note is written
before the push, and also says which workers got their contract. It is in the main checkout's
ignored `reports/claims/`, not in `reports/workers/`, where every folder counts as a live worker.

With a separate workflow repository the claim is made and pushed there. The note stays in the code
checkout. A launch also brings that checkout's base branch up to its remote, since the worktree is
made from it: after the board was fetched, because a finish pushes its code before its board, so the
code is then never older than what the board says; and before the claim is made, so that a checkout
that cannot move stops the launch with nothing claimed.
"""

import contextlib
import json
import os
import re
import subprocess
import sys
import uuid
from pathlib import Path

from . import (
    adapter,
    board_backend,
    config,
    cpu_share,
    shared_main,
    worker_common,
    worker_shared_land,
    worker_state,
)
from .shared_main import Stop

FOLDER = "reports/claims"


def _path(cfg: config.Config, task: str) -> Path:
    return worker_state.main_checkout(cfg.root) / FOLDER / f"{task.lower()}.json"


def _save(cfg: config.Config, task: str, note: dict) -> None:
    path = _path(cfg, task)
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(".partial")
    partial.write_text(json.dumps(note, indent=2) + "\n", encoding="utf-8")
    partial.replace(path)


def _load(cfg: config.Config, task: str) -> dict:
    """This clone's note: the `commit` of its claim and the names of the `started` workers."""
    try:
        note = json.loads(_path(cfg, task).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        note = None
    note = note if isinstance(note, dict) else {}
    commit, started = note.get("commit"), note.get("started")
    return {
        "commit": commit if isinstance(commit, str) else "",
        "started": started if isinstance(started, list) else [],
    }


def forget(cfg: config.Config, task: str) -> None:
    _path(cfg, task).unlink(missing_ok=True)


def forget_released(cfg: config.Config, task: str) -> None:
    """Drop the note once the task is no longer In Progress on the board."""
    if (worker_common.fetch_task(cfg, task) or {}).get("status") != "In Progress":
        forget(cfg, task)


def note_started(cfg: config.Config, task: str, name: str) -> None:
    """The worker has its contract, so `resume` must not send it again."""
    note = _load(cfg, task)
    note["started"] = sorted({*note["started"], name})
    _save(cfg, task, note)


def has_started(cfg: config.Config, task: str, name: str) -> bool:
    return name in _load(cfg, task)["started"]


@contextlib.contextmanager
def one_at_a_time(cfg: config.Config):
    """Two launches of one task in this clone would use one temporary worktree."""
    path = worker_state.main_checkout(cfg.root) / FOLDER / ".lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = cpu_share.lock(path, wait=True) if cpu_share.fcntl is not None else None
    try:
        yield
    finally:
        if fd is not None:
            os.close(fd)


class ClaimBench(worker_shared_land.BoardBench):
    """Builds the commit that claims a task. Its worktree is the board's, so a conflict that a
    person resolves there serves `worker commit` as well."""

    cargo = "the claim"

    def __init__(
        self,
        cfg: config.Config,
        task: str,
        paths: list[str],
        name: str,
        record: str,
        new_worktree: bool,
    ):
        super().__init__(cfg, task, paths)
        self.agent, self.record = name, record
        self.brings_code = new_worktree and cfg.linked
        self.wrote = False

    def build(self, theirs: str, mine: str) -> str:
        if self.seen is None:
            self.open(theirs)
        self.undo_unpushed_claim(theirs)
        self.unite(theirs, mine)
        self.refuse_code(theirs)
        self.refuse_renumbered(theirs)
        self.equip()
        claimable = self.claimable()
        if self.brings_code:
            self.bring_code()
        if claimable:
            self.write()
        elif self.within(mine, theirs):
            return theirs
        return self.quick_steps()

    def bring_code(self) -> None:
        code = self.main.root
        base = shared_main.bases(self.main)[code]
        shared_main.catch_up(worker_state.main_checkout(code), base)

    def undo_unpushed_claim(self, theirs: str) -> None:
        """Another push came first: judge the task again, without the claim made here."""
        here = self.ask(self.top, "rev-parse", "HEAD")
        if here == _load(self.main, self.task)["commit"] and not self.within(here, theirs):
            self.ask(self.top, "checkout", "-q", "--detach", f"{here}^")

    def refuse_renumbered(self, theirs: str) -> None:
        """The id that was asked for is another clone's task now."""
        text = self.ask(self.top, "log", "--format=%B", f"{theirs}..HEAD")
        found = re.search(rf"^Renumbered: {re.escape(self.task)} -> (\S+)$", text, re.M)
        if found:
            raise Stop(
                f"another clone pushed a task {self.task} first, so yours becomes {found[1]}. Run "
                f"`{self.main.cli} worker commit {self.task}` to share that, then launch {found[1]}"
            )

    def claimable(self) -> bool:
        """True for a task to claim, False for one that this clone has claimed. Stops otherwise."""
        task = worker_common.fetch_task(self.cfg, self.task)
        if not worker_common.task_title(task):
            raise Stop(f"task {self.task} not found on the board")
        if problem := worker_common.open_question_refusal(self.task, task):
            raise Stop(problem)
        status = task.get("status")
        if status == "Done":
            raise Stop(f"{self.task} is Done; to work on it again, set it to To Do first")
        if status != "In Progress":
            return True
        commit, owner = self.newest_claim()
        if commit and commit == _load(self.main, self.task)["commit"]:
            return False
        forget(self.main, self.task)
        share = f"`{self.main.cli} worker commit {self.task}` shares the merge you resolved"
        resolved = f". {share} in {self.top}" if self.held else ""
        raise Stop(
            f"{self.task} is In Progress already, {owner}. Nothing was started here{resolved}"
        )

    def newest_claim(self) -> tuple[str, str]:
        """(the commit that claimed the task last, whose it is), by history and not by date: the
        clocks of two machines differ."""
        only = f"--grep=^Claim {self.task} for "
        shown = "--format=%H%n%an%n%s"
        found = self.ask(self.top, "log", "-1", "--topo-order", shown, only)
        if not found:
            return "", "without a claim commit"
        commit, author, subject = found.splitlines()
        return commit, f"claimed by {author} in {commit[:12]} ({subject})"

    def write(self) -> None:
        """Commit the claim with a random id in its message. One person's two machines may claim in
        the same second: without it both commits would be one, and each clone would own the task."""
        before = self.ask(self.top, "rev-parse", "HEAD")
        unique = f"Claim-Id: {uuid.uuid4().hex}"
        problem = worker_common.commit_claim(self.cfg, self.task, self.agent, self.record, unique)
        commit = self.ask(self.top, "rev-parse", "HEAD")
        if problem or commit == before:
            raise Stop(f"could not claim {self.task}: {problem or 'the board changed nothing'}")
        _save(self.main, self.task, {"commit": commit, "started": []})
        self.wrote = True


def refuse_uncommitted(cfg: config.Config, task: str) -> None:
    """The local branch could not move over an edit of the task's own file."""
    try:
        rel = board_backend.resolve(cfg).call("get", task).get("path")
    except board_backend.BackendError:
        return
    if not isinstance(rel, str) or not rel:
        return
    if worker_common.git_out(cfg.workflow, "status", "--porcelain", "--", rel):
        raise Stop(f"{rel} has uncommitted changes; run `{cfg.cli} worker commit {task}` first")


def take(
    cfg: config.Config, task: str, name: str, record: str, *, new_worktree: bool = False
) -> dict:
    """Own the task on the remote, or raise Stop. Returns it as the board has it afterwards.

    `new_worktree` says that the worker's worktree is still to be made, so a separate code checkout
    has to be up to date. `resume` has one already, which a newer base branch would not change."""
    try:
        with one_at_a_time(cfg):
            refuse_uncommitted(cfg, task)
            paths = worker_common.board_paths(cfg)
            bench = ClaimBench(cfg, task, paths, name, record, new_worktree)
            worker_shared_land.publish(bench)
    except (adapter.AdapterError, RuntimeError, OSError, subprocess.SubprocessError) as err:
        raise Stop(f"could not claim {task}: {err}") from None
    if bench.wrote:
        print(f"claimed {task} on the remote's {bench.name} for @{name}", flush=True)
    else:
        print(f"{task} is claimed by this clone already", flush=True)
        forget_removed_workers(cfg, task)
    return worker_common.fetch_task(cfg, task) or {}


def forget_removed_workers(cfg: config.Config, task: str) -> None:
    """Without a worktree no worker that started is left, so the next one may be resumed."""
    if not has_worktree(cfg, task):
        _save(cfg, task, _load(cfg, task) | {"started": []})


def has_worktree(cfg: config.Config, task: str) -> bool:
    try:
        return worker_common.find_worker(cfg, task)[1].is_dir()
    except Stop:
        return False


def print_ways_on(cfg: config.Config, task: str, resume: str) -> None:
    """After a start that failed the claim stays: how to go on with it, and how to give it back.
    Neither is offered while another worker of this clone has the task."""
    if started := _load(cfg, task)["started"]:
        print(f"{task} already has a worker here: {', '.join(started)}", file=sys.stderr)
        return
    onward = "there is no worktree to resume: launch it again with the same command"
    if has_worktree(cfg, task):
        onward = f"resume with: {resume}"
    release = f'{cfg.cli} board update-status {task} "To Do" && {cfg.cli} worker commit {task}'
    print(f"{task} stays claimed by this clone\n{onward}", file=sys.stderr)
    print(f"release it with: {release}", file=sys.stderr)
