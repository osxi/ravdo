"""`ravdo worker finish <ID>`: the mechanical half of integration (docs/process/integration.md).

Order: merge --no-ff, unmerged-path check, format, check --full, record the check_full outcome,
exit the agent, harvest telemetry, remove the worktree, delete the merged branch, close the
Herdr workspace, then push only when policy.push_after_integrate is true. The first failure
stops the command with everything after it untouched. Judgment stays with the coordinator.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from . import config
from .launcher_herdr import herdr

USAGE = "usage: ravdo worker finish <ID>   (run from the main checkout, after the handoff review)"
LEFT = (
    "left for you: confirm a user can reach the work from a fresh start (reachability); "
    "commit the CIR from the handoff draft; file follow-ups with criteria and a milestone; "
    "check off the criteria and mark the task Done; commit the board and records changes."
)


class Stop(Exception):
    pass


def git_run(cwd: Path, *args: str) -> tuple[int, str]:
    done = subprocess.run(
        ["git", "-C", str(cwd), *args], capture_output=True, text=True, check=False, timeout=600
    )
    return done.returncode, (done.stdout + done.stderr).strip()


def run_cli(cfg: config.Config, *args: str) -> int:
    """Run one `.ravdo/ravdo` subcommand from the project root, output passing through."""
    return subprocess.run([str(cfg.root / cfg.cli), *args], cwd=cfg.root, check=False).returncode


def find_worker(cfg: config.Config, task: str) -> tuple[str, Path]:
    """The task's branch and linked worktree, from `git worktree list`."""
    code, text = git_run(cfg.root, "worktree", "list", "--porcelain")
    stem = f"refs/heads/feat/{task.lower()}-"
    path = None
    for line in text.splitlines():
        if line.startswith("worktree "):
            path = Path(line[9:])
        elif line.startswith("branch ") and line[7:].startswith(stem) and path != cfg.root:
            return line[7:].removeprefix("refs/heads/"), path
    raise Stop(f"no worktree on a feat/{task.lower()}-* branch (already cleaned up?)")


def workspace_for(wt: Path) -> str | None:
    """The Herdr workspace whose worktree is `wt`; None when Herdr shows none."""
    done = herdr("workspace", "list")
    if done.returncode:
        raise Stop(f"herdr workspace list failed: {(done.stderr or done.stdout).strip()}")
    target = wt.resolve()
    for item in json.loads(done.stdout)["result"]["workspaces"]:
        path = (item.get("worktree") or {}).get("path")
        if path and Path(path).resolve() == target:
            return item["workspace_id"]
    return None


def step(label: str, code: int, detail: str = "") -> None:
    if code:
        raise Stop(f"{label} failed{': ' + detail if detail else ''}")
    print(f"ok: {label}", flush=True)


def finish(cfg: config.Config, task: str) -> None:
    task = task.upper()
    low = cfg.prefix.lower()
    if not task.startswith(f"{cfg.prefix}-") or not task[len(cfg.prefix) + 1 :].isdigit():
        raise Stop(f"{task!r} is not a {cfg.prefix}-N task id")
    num = task[len(cfg.prefix) + 1 :]
    branch, wt = find_worker(cfg, task)
    code, dirt = git_run(cfg.root, "status", "--porcelain", "--untracked-files=no")
    if dirt:
        raise Stop("the main checkout has uncommitted changes; commit or stash them first")
    code, dirt = git_run(wt, "status", "--porcelain")
    if dirt:
        raise Stop(f"the worker worktree is dirty: {dirt.splitlines()[0]}")
    name = os.environ.get("AGENT_NAME") or f"{low}{num}"

    code, text = git_run(cfg.root, "merge", "--no-ff", "--no-edit", branch)
    unmerged = git_run(cfg.root, "diff", "--name-only", "--diff-filter=U")[1]
    if unmerged:
        raise Stop(
            f"unmerged paths after merging {branch} (resolve in the coordinator):\n{unmerged}"
        )
    step(f"merge --no-ff {branch}", code, text)
    step("format", run_cli(cfg, "format"))
    step("check --full", run_cli(cfg, "check", "--full"))
    step(
        "telemetry outcome check_full",
        run_cli(cfg, "telemetry", "outcome", task, "check_full", "true"),
    )
    done = herdr("agent", "exit", name)
    step(f"exit agent {name}", done.returncode, (done.stderr or done.stdout).strip())
    step("telemetry harvest", run_cli(cfg, "telemetry", "harvest", task))
    workspace = workspace_for(wt)  # look it up while the worktree still exists
    code, text = git_run(cfg.root, "worktree", "remove", str(wt))
    step("remove worktree", code, text)
    code, text = git_run(cfg.root, "branch", "-d", branch)
    step(f"delete merged branch {branch}", code, text)
    if workspace:
        done = herdr("workspace", "close", "--group", workspace)
        step(f"close workspace {workspace}", done.returncode, (done.stderr or done.stdout).strip())
    else:
        print("note: no Herdr workspace matched the worktree; nothing to close")
    if cfg.get("policy", "push_after_integrate") is True:
        code, text = git_run(cfg.root, "push")
        step("push (policy.push_after_integrate)", code, text)
    else:
        print("not pushing: policy.push_after_integrate is not true")
    print(LEFT)


def main(cfg: config.Config, args: list[str]) -> int:
    if len(args) != 1:
        print(f"ravdo: worker: {USAGE}", file=sys.stderr)
        return 2
    try:
        finish(cfg, args[0])
    except (Stop, OSError, subprocess.SubprocessError, RuntimeError, KeyError, ValueError) as err:
        print(f"ravdo: worker finish: {err}; nothing after this step ran", file=sys.stderr)
        return 1
    return 0
