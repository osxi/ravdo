"""Shared worker helpers below launch, claim, and integration."""

import os
import subprocess
from pathlib import Path

from . import (
    adapter,
    board_backend,
    config,
    open_questions,
    records_store,
    recordshape,
    worker_state,
)
from .shared_main import Stop

CODEX_PERMISSIONS = ".codex/rules/worker.local.rules"
FALLBACK_PATHS = {"board": "backlog", "records": "docs/records"}  # an adapter without `paths`


def fetch_task(cfg: config.Config, task_id: str) -> dict | None:
    try:
        task = board_backend.resolve(cfg).call("get", task_id)["task"]
    except board_backend.BackendError:
        return None
    return task if isinstance(task, dict) else None


def open_question_refusal(task_id: str, task: dict) -> str | None:
    """Launch waits for the operator: answered or deferred questions pass, open ones do not."""
    pending = open_questions.unanswered(task.get("body"))
    if not pending:
        return None
    listed = "; ".join(q["text"] for q in pending)
    return (
        f"{task_id} has unanswered open questions: {listed}. Ask them in the up-front "
        "confirmation, then mark each answered [x] or deferred [~] in the task and launch again"
    )


def commit_claim(
    cfg: config.Config, task_id: str, name: str, record: str, body: str = ""
) -> str | None:
    """The claim's board edit and its commit, on whatever the workflow folder has checked out.
    None on success, otherwise why it was not done; git and the board may also raise.
    `body` is what the commit message says below its subject.

    The same claim again, committed already, is a success without a new commit.
    """
    home = cfg.workflow
    backend = board_backend.resolve(cfg)
    rel = backend.call("get", task_id).get("path")
    if not isinstance(rel, str) or not rel:
        return f"the board gave no task file path for {task_id}"
    target = (home / rel).resolve()
    if not target.is_file() or not target.is_relative_to(home.resolve()):
        return f"the board's task file path {rel!r} is not a file in the project"
    if git_out(home, "status", "--porcelain", "--", rel).strip():
        return f"{rel} has uncommitted changes"
    if "claim" in backend.capabilities(complete=False)["verbs"]:
        backend.call("claim", task_id, f"@{name}", record)
        if not git_out(home, "status", "--porcelain", "--", rel).strip():
            return None
    else:
        edit = ["task", "edit", task_id, "-s", "In Progress", "-a", f"@{name}"]
        rc = backend.passthrough([*edit, "--append-notes", record], stdin=subprocess.DEVNULL)
        if rc:
            return f"the board's task edit exited {rc}"
    git_out(home, "add", "--", rel)
    message = ["-m", f"Claim {task_id} for {name}", *(["-m", body] if body else [])]
    git_out(home, "commit", "-q", *message, "--", rel)
    return None


def task_title(task: dict | None) -> str:
    title = (task or {}).get("title")
    return title.strip() if isinstance(title, str) else ""


def is_codex_worktree(wt: Path) -> bool:
    """A Codex worker cannot commit, so its finished work stays uncommitted (RV-340)."""
    return (wt / CODEX_PERMISSIONS).is_file()


def dirty_entries(porcelain: str) -> list[str]:
    """`git status --porcelain` lines, without the placeholder Codex's sandbox leaves."""
    return [line for line in porcelain.splitlines() if line != "?? .aws"]


def git_out(wt: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(wt), *args], capture_output=True, text=True, check=False, timeout=10
    )
    if done.returncode:
        raise RuntimeError(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout


def last_line(path: Path) -> str:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    return lines[-1] if lines else ""


def git_run(cwd: Path, *args: str) -> tuple[int, str]:
    """(exit code, output). A warning is part of it only on failure: callers read names and ids."""
    done = subprocess.run(
        ["git", "-C", str(cwd), *args], capture_output=True, text=True, check=False, timeout=600
    )
    return done.returncode, (done.stdout + (done.stderr if done.returncode else "")).strip()


def run_cli(cfg: config.Config, *args: str) -> int:
    """Run one `.ravdo/ravdo` subcommand from the project root, output passing through.

    The project is the one in `cfg`, whatever root this process inherited.
    """
    roots = ("RAVDO_ROOT", "RAVDO_CODE_ROOT", "RAVDO_CONFIG")
    env = {key: value for key, value in os.environ.items() if key not in roots}
    argv = [str(cfg.root / cfg.cli), *args]
    return subprocess.run(argv, cwd=cfg.root, env=env, check=False).returncode


def find_worker(cfg: config.Config, task: str) -> tuple[str, Path]:
    """The task's branch and linked worktree, from `git worktree list`.

    A sandboxed worker's worktree is detached: launch's record names its branch, and whatever its
    HEAD says is ignored, because that worker can write it.
    """
    code, text = git_run(cfg.root, "worktree", "list", "--porcelain")
    stem = f"feat/{task.lower()}-"
    recorded = {Path(r["worktree"]).resolve(): r["branch"] for r in worker_state.records(cfg.root)}
    for block in text.split("\n\n"):
        facts = dict(line.partition(" ")[::2] for line in block.splitlines())
        path = Path(facts.get("worktree", ""))
        if "worktree" not in facts or path == cfg.root:
            continue
        branch = facts.get("branch", "").removeprefix("refs/heads/")
        branch = recorded.get(path.resolve(), branch)
        if branch.startswith(stem):
            return branch, path
    raise Stop(f"no worktree on a feat/{task.lower()}-* branch (already cleaned up?)")


def parse_task(cfg: config.Config, task: str) -> tuple[str, str, str]:
    """(upper-case id, number, agent name) for a `<prefix>-N` id."""
    task = task.upper()
    if not task.startswith(f"{cfg.prefix}-") or not task[len(cfg.prefix) + 1 :].isdigit():
        raise Stop(f"{task!r} is not a {cfg.prefix}-N task id")
    num = task[len(cfg.prefix) + 1 :]
    return task, num, os.environ.get("AGENT_NAME") or f"{cfg.prefix.lower()}{num}"


def step(label: str, code: int, detail: str = "") -> None:
    if code:
        raise Stop(f"{label} failed{': ' + detail if detail else ''}")
    print(f"ok: {label}", flush=True)


def board_paths(cfg: config.Config) -> list[str]:
    """The paths the close-out commit may touch: the board and records adapters' `paths`.

    A missing or broken selected adapter, or an unsafe path, stops the command (ADR-0007).
    """
    out = []
    for seam, found in (("board", board_backend.resolve), ("records", records_store.resolve)):
        try:
            caps = found(cfg).capabilities(complete=False)
        except adapter.AdapterError as err:
            raise Stop(f"cannot read the {seam} paths: {err}") from None
        paths = caps.get("paths", [FALLBACK_PATHS[seam]])
        if not isinstance(paths, list) or not all(recordshape.relative_path(p) for p in paths):
            raise Stop(f"the {seam} adapter's paths must be a list of project-relative paths")
        out += [p for p in paths if p not in out]
    return out


def keep_main_task_file(where: Path, unmerged: str) -> str:
    """Resolve conflicts confined to task files in main's favor, in the checkout `where` that merges
    onto main; return the paths still unmerged.

    The coordinator owns task-file edits during a slice (delegation.md); a worker's note there
    is dropped from the merge (it stays on the branch) and the handoff carries the content. A
    branch may carry several tasks, so every conflicted `backlog/tasks/` file is resolved.
    """
    paths = unmerged.splitlines()
    mine = [p for p in paths if p.startswith("backlog/tasks/")]
    if not mine or len(mine) < len(paths):  # another file conflicts: leave the merge open
        return unmerged
    for path in mine:
        step(f"keep main's {path}", git_run(where, "checkout", "--ours", "--", path)[0])
        step(f"stage {path}", git_run(where, "add", "--", path)[0])
        print(f"dropped the worker's edits to {path}: workers leave notes in the handoff")
    code, text = git_run(where, "commit", "--no-edit")
    step("commit the merge", code, text)
    return ""
