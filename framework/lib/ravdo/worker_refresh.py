"""`ravdo worker refresh <ID>`: rebase an idle worker's branch on the base branch.

A Codex sandbox cannot rebase (its git directory is read-only), so the coordinator refreshes a
stale branch from the main checkout. Refuses a working or blocked agent and a dirty worktree. On a
conflict the rebase is aborted, the branch is left as it was and the conflicting files are listed.
"""

import sys
from pathlib import Path

from . import adapter, config, monitor
from .worker_finish import Stop, find_worker, git_run, parse_task

USAGE = "usage: ravdo worker refresh <ID>   (rebase an idle worker's branch on the base branch)"
BUSY = ("working", "blocked")


def agent_status(cfg: config.Config, name: str, wt: Path) -> str:
    result = monitor.resolve(cfg).call("status", payload={"worker": name, "worktree": str(wt)})
    return result["status"]


def dirt(wt: Path) -> list[str]:
    """Uncommitted paths; Codex's empty `.aws` placeholder is not dirt."""
    code, text = git_run(wt, "status", "--porcelain")
    if code:
        raise Stop(f"git status failed: {text}")
    return [line.strip() for line in text.splitlines() if line.strip() != "?? .aws"]


def refresh(cfg: config.Config, task_arg: str) -> None:
    task, _, name = parse_task(cfg, task_arg)
    branch, wt = find_worker(cfg, task)
    base = config.worker_base(cfg)
    status = agent_status(cfg, name, wt.resolve())
    if status in BUSY:
        raise Stop(f"{name} is {status}; refresh only an idle worker")
    left = dirt(wt)
    if left:
        shown = " ".join(line.split(None, 1)[-1] for line in left[:5])
        raise Stop(f"{wt} has uncommitted changes ({shown}); the worker must commit first")
    if git_run(wt, "merge-base", "--is-ancestor", base, "HEAD")[0] == 0:
        print(f"{branch} is up to date with {base}; nothing to rebase")
        return
    code, text = git_run(wt, "rebase", base)
    if code:
        _, files = git_run(wt, "diff", "--name-only", "--diff-filter=U")
        aborted, detail = git_run(wt, "rebase", "--abort")
        listed = ", ".join(files.splitlines()) or text
        state = "rebase aborted, branch unchanged" if not aborted else f"abort failed: {detail}"
        raise Stop(f"rebasing {branch} on {base} hit a conflict in {listed}; {state}")
    _, count = git_run(wt, "rev-list", "--count", f"{base}..HEAD")
    print(f"rebased {branch} on {base}: {count} commits on top")


def main(cfg: config.Config, args: list[str]) -> int:
    if len(args) != 1:
        print(f"ravdo: worker: {USAGE}", file=sys.stderr)
        return 2
    try:
        refresh(cfg, args[0])
    except (Stop, adapter.AdapterError, OSError) as err:
        print(f"ravdo: worker refresh: {err}", file=sys.stderr)
        return 1
    return 0
