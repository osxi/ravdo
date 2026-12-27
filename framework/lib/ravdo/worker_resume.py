"""`ravdo worker resume`, `read` and `send`: talk to a launched worker through its launcher.

`resume` finishes a launch that stopped before the agent got its contract. The human has cleared
what blocked the start; the launcher's `resume` verb then delivers the rendered contract in the
retained worktree (Herdr: to the agent running there; headless: to a new process) and core claims
the task. With `[policy] shared_main` the claim comes first, and the launch that stopped has pushed
it already (worker_claim.py). `read` prints a worker's progress and `send` gives it a correction.
"""

import os
import shlex
import sys
from pathlib import Path

from . import (
    adapter,
    config,
    launcher,
    shared_main,
    telemetry,
    worker_claim,
    worker_common,
    worker_launch,
    worker_linked,
    worker_sandbox,
    worker_state,
)
from .shared_main import Stop

READ_USAGE = "usage: ravdo worker read <ID>   (what the worker is doing, from its pane or log)"
SEND_USAGE = (
    'usage: ravdo worker send <ID> "<message>"   '
    "(a correction to the same session; a headless worker takes it once its turn has ended)"
)


def sandbox_settings(cfg: config.Config, wt: Path, kind: str) -> Path | None:
    """The settings file this worktree's agent must run with; None for an unsandboxed worker."""
    record = worker_state.for_worktree(cfg.root, wt)
    if record is None and not worker_sandbox.enabled(cfg, kind):
        return None
    if record is None:
        raise Stop(f"{wt} was not prepared for the sandbox; remove it and launch again")
    path = worker_state.folder(cfg.root, record["branch"]) / worker_state.SETTINGS
    if not path.is_file():
        raise Stop(f"the sandbox settings {path} are missing; remove {wt} and launch again")
    return path


def able(cfg: config.Config, wt: Path, verb: str) -> launcher.Launcher:
    selected = launcher.resolve(cfg, wt)
    if not selected.has(verb):
        raise Stop(
            f"launcher {selected.name} does not list `{verb}` (docs/process/worker-launchers.md)"
        )
    return selected


def resume(cfg: config.Config, args: list[str]) -> None:
    num, kind, model, effort, refs, notes = args
    refusal = worker_launch.check_request(cfg, num, kind, model, effort)
    if refusal:
        raise Stop(refusal)
    task_id = f"{cfg.prefix}-{num}"
    task = worker_common.fetch_task(cfg, task_id)
    title = worker_common.task_title(task)
    if not title:
        raise Stop(f"task {task_id} not found on the board")
    low = cfg.prefix.lower()
    name = os.environ.get("AGENT_NAME") or f"{low}{num}"
    shared = shared_main.enabled(cfg)
    may_be_ours = shared and not worker_claim.has_started(cfg, task_id, name)
    if task.get("status") in (("Done",) if may_be_ours else ("In Progress", "Done")):
        raise Stop(f"{task_id} is {task['status']}; its contract was delivered or claimed already")
    refusal = worker_common.open_question_refusal(task_id, task) or worker_linked.problem(cfg)
    if refusal:
        raise Stop(refusal)
    branch, wt = worker_common.find_worker(cfg, task_id)
    selected = able(cfg, wt, "resume")
    base = config.worker_base(cfg)
    settings = sandbox_settings(cfg, wt, kind)
    files = (
        worker_launch.sandbox_files(task_id, task)
        if settings
        else worker_launch.permission_files(kind)
    )
    missing = [f["path"] for f in files if not (wt / f["path"]).is_file()]
    if missing:
        raise Stop(f"{wt} has no worker permissions ({', '.join(missing)}); nothing was sent")
    alone = worker_launch.one_turn(selected)
    if shared:
        record = worker_launch.claim_record(name, kind, model, effort)
        title = worker_common.task_title(worker_claim.take(cfg, task_id, name, record))
    handoff = wt / "reports" / f"{low}-{num}-handoff.md"
    handoff.parent.mkdir(parents=True, exist_ok=True)
    text = worker_launch.render_contract(
        cfg, task_id, branch, handoff, title, refs, notes, kind, bool(settings), alone
    )  # fmt: skip
    flags = worker_sandbox.agent_flags(settings) if settings else []
    req = {
        "worker": name,
        "worktree": str(wt.resolve()),
        "task": task_id,
        "branch": branch,
        "kind": kind,
        "model": model,
        "effort": effort,
        "agent_args": [*worker_launch.agent_args(kind, model, effort), *flags],
        "sandbox_settings": str(settings or ""),
        "contract": text,
    }
    selected.call("resume", payload=req)
    provider, where = (kind, model, effort), (branch, str(wt), str(handoff), base)
    worker_launch.launched(cfg, task_id, name, provider, where, "resumed")


def read(cfg: config.Config, args: list[str]) -> None:
    task, _, name = worker_common.parse_task(cfg, args[0])
    _, wt = worker_common.find_worker(cfg, task)
    req = {"worker": name, "worktree": str(wt.resolve())}
    print(able(cfg, wt, "read").call("read", payload=req)["text"].rstrip())


def send(cfg: config.Config, args: list[str]) -> None:
    task, num, name = worker_common.parse_task(cfg, args[0])
    _, wt = worker_common.find_worker(cfg, task)
    req = {"worker": name, "worktree": str(wt.resolve()), "message": args[1]}
    # Counted before the message: the worker may commit while this command still waits.
    _, commits = worker_common.git_run(
        wt, "rev-list", "--count", f"{config.worker_base(cfg)}..HEAD"
    )
    handoff = wt / "reports" / f"{cfg.prefix.lower()}-{num}-handoff.md"
    # Before that, a message is an answer or "continue", not a correction round (wave.md).
    correction = worker_common.last_line(handoff) == "HANDOFF COMPLETE"
    able(cfg, wt, "send").call("send", payload=req)
    print(f"sent to {name}")
    if correction:
        telemetry.count(cfg, task, "corrections")
    watch = shlex.join([name, str(wt), str(handoff), commits, "Review fixes"])
    print(f"watch: {cfg.cli} worker watch {watch}")


COMMANDS = {  # verb: (function, its arguments, usage)
    "resume": (resume, 6, worker_launch.RESUME_USAGE),
    "read": (read, 1, READ_USAGE),
    "send": (send, 2, SEND_USAGE),
}


def main(cfg: config.Config, verb: str, args: list[str]) -> int:
    run, count, usage = COMMANDS[verb]
    if len(args) != count or not args[-1] and verb == "send":
        print(f"ravdo: worker: {usage}", file=sys.stderr)
        return 2
    try:
        run(cfg, args)
    except (
        Stop,
        worker_state.Refused,
        adapter.AdapterError,
        RuntimeError,
        OSError,
        KeyError,
        ValueError,
    ) as err:
        return worker_launch.fail(f"{verb}: {err}", 1)
    return 0
