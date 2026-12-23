"""`ravdo worker resume`: finish a launch that stopped before the agent got its contract.

The human has cleared what blocked the start (an update or folder-trust prompt) and the agent runs
in the retained worktree. This finds it there, gives it the launch's agent name, sends the rendered
contract and claims the task. A prompt still on screen gets no input, and no pane is closed.
Herdr only: the launcher profile has no verb for an already running agent.
"""

import os
import shlex
from pathlib import Path

from . import adapter, config, launcher, launcher_herdr, worker, worker_sandbox, worker_state
from .worker_finish import Stop, find_worker

READY = ("idle", "done")  # working: busy with something else; blocked: a dialog for the human


def running_agent(wt: Path, kind: str, start: str) -> dict:
    """The one `kind` agent Herdr shows in `wt`, named or not."""
    found = [
        item
        for item in launcher_herdr.herdr_json("agent", "list")["agents"]
        if item.get("agent") == kind
        and any(
            item.get(key) and Path(item[key]).resolve() == wt.resolve()
            for key in ("foreground_cwd", "cwd")
        )
    ]
    if not found:
        raise Stop(
            f"no running {kind} agent in {wt}; start it in a Herdr pane there with "
            f"`{start}`, then resume again"
        )
    if len(found) > 1:
        panes = ", ".join(item["pane_id"] for item in found)
        raise Stop(f"{len(found)} {kind} agents run in {wt} (panes {panes}); keep only one")
    return found[0]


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


def check_sandboxed(pane: str, settings: Path, start: str) -> None:
    """The human may have started the agent by hand: read its real command line."""
    info = launcher_herdr.herdr_json("pane", "process-info", "--pane", pane)["process_info"]
    running = [p.get("argv") or [] for p in info.get("foreground_processes", [])]
    if not any(worker_sandbox.started_with(argv, settings) for argv in running):
        raise Stop(
            f"the agent in pane {pane} runs without the sandbox flags; nothing was sent. Exit it "
            f"and start it there with `{start}`"
        )


def resume(cfg: config.Config, args: list[str]) -> None:
    num, kind, model, effort, refs, notes = args
    refusal = worker.check_request(cfg, num, kind, model, effort)
    if refusal:
        raise Stop(refusal)
    selected = cfg.get("worker", "launcher", default=launcher.DEFAULT)
    if selected != launcher.DEFAULT:
        raise Stop(f"resume needs the herdr launcher; [worker] launcher is {selected!r}")
    task_id = f"{cfg.prefix}-{num}"
    task = worker.fetch_task(cfg, task_id)
    title = worker.task_title(task)
    if not title:
        raise Stop(f"task {task_id} not found on the board")
    if task.get("status") in ("In Progress", "Done"):
        raise Stop(f"{task_id} is {task['status']}; its contract was delivered or claimed already")
    refusal = worker.open_question_refusal(task_id, task)
    if refusal:
        raise Stop(refusal)
    branch, wt = find_worker(cfg, task_id)
    base = config.worker_base(cfg)
    settings = sandbox_settings(cfg, wt, kind)
    files = worker.sandbox_files(task_id, task) if settings else worker.permission_files(kind)
    missing = [f["path"] for f in files if not (wt / f["path"]).is_file()]
    if missing:
        raise Stop(f"{wt} has no worker permissions ({', '.join(missing)}); nothing was sent")
    low = cfg.prefix.lower()
    name = os.environ.get("AGENT_NAME") or f"{low}{num}"
    flags = worker_sandbox.agent_flags(settings) if settings else []
    start = shlex.join([kind, *worker.agent_args(kind, model, effort), *flags])
    agent = running_agent(wt, kind, start)
    pane = agent["pane_id"]
    if settings:
        check_sandboxed(pane, settings, start)
    if launcher_herdr.update_prompt(pane):
        raise Stop(
            f"pane {pane} still shows a startup update prompt; no keys sent. "
            "Answer it there yourself, then resume again"
        )
    if agent.get("agent_status") not in READY:
        raise Stop(
            f"the agent in pane {pane} is {agent.get('agent_status')}, not waiting for input; "
            "nothing was sent"
        )
    if agent.get("name") != name:
        launcher_herdr.herdr_json("agent", "rename", pane, name)
    handoff = wt / "reports" / f"{low}-{num}-handoff.md"
    handoff.parent.mkdir(parents=True, exist_ok=True)
    text = worker.render_contract(
        cfg, task_id, branch, handoff, title, refs, notes, kind, bool(settings)
    )
    done = launcher_herdr.herdr("agent", "prompt", name, text)
    if done.returncode:
        detail = (done.stderr or done.stdout).strip()
        raise Stop(f"agent prompt failed, the pane is left open: {detail}")
    rejected = launcher_herdr.rejection(name)
    if rejected:
        raise Stop(f"{name} rejected the contract (check the model and flags): {rejected}")
    launcher_herdr.confirm_submitted(name, pane, wt, cfg.cli)
    provider, where = (kind, model, effort), (branch, str(wt), str(handoff), base)
    worker.launched(cfg, task_id, name, provider, where, "resumed")


def main(cfg: config.Config, args: list[str]) -> int:
    if len(args) != 6:
        return worker.fail(worker.RESUME_USAGE)
    try:
        resume(cfg, args)
    except (
        Stop,
        worker_state.Refused,
        adapter.AdapterError,
        RuntimeError,
        OSError,
        KeyError,
        ValueError,
    ) as err:
        return worker.fail(f"resume: {err}", 1)
    return 0
