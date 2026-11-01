"""`ravdo worker launch|watch`: start a Herdr worker on a board task and watch for its events.

The contract text is the template in docs/process/worker-contract.md; the permission files are in
framework/worker/. Herdr's CLI output is not a stable API: the JSON fields read here are pinned in
tests/test_worker.py and in docs/process/delegation.md.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import board_backend, config

FRAMEWORK = Path(__file__).resolve().parents[2]
FILES = FRAMEWORK / "worker"
CONTRACT_DOC = FRAMEWORK / "docs" / "process" / "worker-contract.md"

LAUNCH_USAGE = (
    "usage: ravdo worker launch [--allow-repo-mismatch] <N> <slug> <claude|codex> "
    '<model> <effort> "<refs>" "<notes>"\n'
    "  N      task number (<prefix>-N)      slug   branch suffix: feat/<prefix>-N-<slug>\n"
    '  refs   records to read, e.g. "ADR-0012, CIR-0073"\n'
    "  notes  one or two lines of slice notes not in the task (may be empty)\n"
    "  env    HERDR_WS: workspace to open from (default: the focused one)\n"
    "         AGENT_NAME: agent name (default <prefix>N; "
    "set it when two parts of one task run at once)\n"
    "  repo   worktrees use that workspace's repo; it must match the current project's repo\n"
    "         --allow-repo-mismatch explicitly permits a different workspace repo"
)
WATCH_USAGE = (
    "usage: ravdo worker watch <agent> <worktree> <handoff-file> [min-commits] [must-contain]\n"
    "  Speaks only on BLOCKED, READY, a finished handoff over a dirty worktree, "
    "~10 min idle, and gone."
)
USAGE = f"{LAUNCH_USAGE}\n{WATCH_USAGE}"

CODEX_EXTRAS = (
    " You do not read CLAUDE.md: use only .ravdo/ravdo, never pipe its output, "
    "and if a headless run hangs run suites one at a time. "
    "Git status, diff, add and commit are allowed and required; do not ask."
)
POLL_SECONDS = 15
IDLE_POLLS = 40  # 40 polls of 15 s: about 10 minutes
START_DELAY = 20  # let a fresh agent settle before the first poll
SETTLE_SECONDS = 5  # after the contract is sent, let the agent print a startup rejection
REJECTED = re.compile(
    r"not supported|unsupported model|unknown model|invalid model|model .*not found"
    r"|unexpected argument|unrecognized (?:option|arguments?)|^\s*usage:",
    re.I,
)


def fail(message: str, code: int = 2) -> int:
    print(f"ravdo: worker: {message}", file=sys.stderr)
    return code


def herdr(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["herdr", *args], capture_output=True, text=True, check=False)


def herdr_json(*args: str) -> dict:
    done = herdr(*args)
    if done.returncode:
        raise RuntimeError(
            f"herdr {' '.join(args[:2])} failed: {(done.stderr or done.stdout).strip()}"
        )
    return json.loads(done.stdout)["result"]


def contract_template() -> str:
    """The fenced block under `## Template` in worker-contract.md."""
    text = CONTRACT_DOC.read_text(encoding="utf-8")
    match = re.search(r"^## Template\n+```[a-z]*\n(.*?)^```", text, re.S | re.M)
    if not match:
        raise RuntimeError(f"{CONTRACT_DOC}: no fenced block under '## Template'")
    return match.group(1).rstrip("\n")


def task_title(cfg: config.Config, task_id: str) -> str | None:
    try:
        task = board_backend.resolve(cfg).call("get", task_id)["task"]
    except board_backend.BackendError:
        return None
    title = task.get("title") if isinstance(task, dict) else None
    return title.strip() if isinstance(title, str) and title.strip() else None


def render_contract(
    cfg: config.Config,
    task_id: str,
    branch: str,
    handoff: Path,
    title: str,
    refs: str,
    notes: str,
    kind: str,
) -> str:
    prefix = cfg.prefix
    text = contract_template()
    text = text.replace("feat/{prefix}-N-slug", branch).replace("{prefix}-N", task_id)
    text = (
        text.replace("{prefix}", prefix)
        .replace("{check}", f"{cfg.cli} check")
        .replace("{handoff}", str(handoff))
    )
    text = text.replace(f"task {task_id} in", f"task {task_id} ({title}) in", 1)
    extra = (
        f"\nThe task: `{cfg.cli} backlog task {task_id} --plain`. "
        f"Records to read: {refs or 'none'}. "
        f"Check: `{cfg.cli} check --jobs 4`."
    )
    if notes:
        extra += f"\n{notes}"
    return text + extra + (CODEX_EXTRAS if kind == "codex" else "")


def install_permissions(cfg: config.Config, wt: Path, kind: str) -> None:
    if kind == "claude":
        target = wt / ".claude" / "settings.local.json"
        source = FILES / "claude-settings.json"
    else:
        target = wt / ".codex" / "rules" / "worker.local.rules"
        source = FILES / "codex-worker.rules"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def agent_args(kind: str, model: str, effort: str) -> list[str]:
    if kind == "claude":
        return ["--model", model, "--effort", effort]
    return [
        "-m",
        model,
        "-c",
        f"model_reasoning_effort={effort}",
        "-s",
        "workspace-write",
        "-a",
        "on-request",
    ]


def stop_not_ready(name: str, pane: str, wt: Path, kind: str) -> None:
    """Trust belongs to the human; an unready agent must receive no keyboard input."""
    closed = herdr("pane", "close", pane)
    message = (
        f"{name} not ready (possible folder-trust prompt); no keys sent. "
        f"Open the retained worktree {wt}, run {kind} there yourself, review and "
        "approve its folder-trust prompt if appropriate, then continue the task manually. "
        "The branch and checkout remain; do not repeat launch with the same slug."
    )
    if closed.returncode:
        message += (
            f" Cleanup failed: {(closed.stderr or closed.stdout).strip()}; "
            f"close the worker pane with: herdr pane close {pane}"
        )
    else:
        message += " The worker pane was closed."
    raise RuntimeError(message)


def not_ready(done: subprocess.CompletedProcess) -> bool:
    return done.returncode != 0 and "agent_not_ready" in done.stdout + done.stderr


def send_contract(name: str, contract: str, pane: str, wt: Path, kind: str) -> None:
    """Send once; stop without answering any prompt that blocks submission."""
    done = herdr("agent", "prompt", name, contract)
    if not_ready(done):
        stop_not_ready(name, pane, wt, kind)
    if done.returncode:
        raise RuntimeError(f"agent prompt failed: {(done.stderr or done.stdout).strip()}")


def rejection(name: str) -> str | None:
    """The agent's own line when its pane reports an unsupported model or a usage error."""
    time.sleep(SETTLE_SECONDS)
    for line in herdr("agent", "read", name).stdout.splitlines():
        if REJECTED.search(line):
            return line.strip().lstrip("■•> ").strip()
    return None


def launch(cfg: config.Config, args: list[str]) -> int:
    allow_mismatch = args[:1] == ["--allow-repo-mismatch"]
    if allow_mismatch:
        args = args[1:]
    if len(args) != 7:
        return fail(LAUNCH_USAGE)
    num, slug, kind, model, effort, refs, notes = args
    if not num.isdigit():
        return fail(f"task number must be digits, got {num!r}")
    if kind not in ("claude", "codex"):
        return fail("kind must be claude or codex")
    allowed = cfg.get("models", "allowed")
    if model not in allowed:
        return fail(f"model {model!r} is not in models.allowed ({', '.join(allowed)})")
    if not effort:
        return fail("an explicit effort is required; never rely on the tool's default")
    prefix = cfg.prefix
    task_id = f"{prefix}-{num}"
    title = task_title(cfg, task_id)
    if title is None:
        return fail(f"task {task_id} not found on the board", 1)
    low = prefix.lower()
    branch, label = f"feat/{low}-{num}-{slug}", f"{low}-{num}"
    name = os.environ.get("AGENT_NAME") or f"{low}{num}"
    try:
        selected = os.environ.get("HERDR_WS")
        workspaces = herdr_json("workspace", "list")["workspaces"]
        workspace = next(
            (w for w in workspaces if w["workspace_id"] == selected)
            if selected
            else (w for w in workspaces if w["focused"]),
            None,
        )
        if workspace is None:
            raise RuntimeError(
                f"Herdr workspace {selected!r} not found"
                if selected
                else "no focused Herdr workspace (set HERDR_WS)"
            )
        ws = workspace["workspace_id"]
        if not allow_mismatch:
            check_repository(cfg.root, workspace)
        base = config.worker_base(cfg, Path(workspace["worktree"]["repo_root"]))
        made = herdr_json(
            "worktree",
            "create",
            "--workspace",
            ws,
            "--branch",
            branch,
            "--base",
            base,
            "--label",
            label,
        )
        wt, pane = Path(made["worktree"]["path"]), made["root_pane"]["pane_id"]
        (wt / "reports").mkdir(parents=True, exist_ok=True)
        install_permissions(cfg, wt, kind)
        started = herdr(
            "agent",
            "start",
            name,
            "--kind",
            kind,
            "--pane",
            pane,
            "--",
            *agent_args(kind, model, effort),
        )
        if not_ready(started):
            stop_not_ready(name, pane, wt, kind)
        elif started.returncode:
            raise RuntimeError(f"agent start failed: {(started.stderr or started.stdout).strip()}")
        handoff = wt / "reports" / f"{label}-handoff.md"
        send_contract(
            name,
            render_contract(cfg, task_id, branch, handoff, title, refs, notes, kind),
            pane,
            wt,
            kind,
        )
        rejected = rejection(name)
        if rejected:
            raise RuntimeError(
                f"{name} rejected its launch (check the model and flags): {rejected}"
            )
    except (RuntimeError, StopIteration, KeyError, json.JSONDecodeError) as err:
        return fail(str(err) or "no focused Herdr workspace (set HERDR_WS)", 1)
    print(f"launched {name} ({kind} {model} {effort}) on {branch}, workspace {label}")
    print(f'claim on {base}: {cfg.cli} backlog task edit {task_id} -s "In Progress" -a @{name}')
    print(f"watch: {cfg.cli} worker watch {name} {wt} {handoff}")
    return 0


def check_repository(project: Path, workspace: dict) -> None:
    """Compare Git identities so linked worktrees and symlink paths still match."""
    repo = (workspace.get("worktree") or {}).get("repo_root")
    if not repo:
        raise RuntimeError(f"workspace {workspace['workspace_id']} has no repository root")
    common = git_out(project, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    target = git_out(Path(repo), "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    if not common or not target or Path(common).resolve() != Path(target).resolve():
        raise RuntimeError(
            f"workspace repo {repo} does not match project {project}; "
            "select a matching HERDR_WS or pass --allow-repo-mismatch"
        )


def agent_status(agent: str) -> str:
    done = herdr("agent", "get", agent)
    if done.returncode:
        return "gone"
    try:
        return json.loads(done.stdout)["result"]["agent"]["agent_status"]
    except (json.JSONDecodeError, KeyError):
        return "gone"


def git_out(wt: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(wt), *args], capture_output=True, text=True, check=False
    )
    return done.stdout if done.returncode == 0 else ""


def last_line(path: Path) -> str:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return ""
    return lines[-1] if lines else ""


def watch(
    agent: str,
    wt: Path,
    handoff: Path,
    min_commits: int | str = 0,
    must: str = "",
    *,
    base: str | None = None,
    interval: float = POLL_SECONDS,
    idle_polls: int = IDLE_POLLS,
    delay: float = 0,
) -> int:
    """One line per event worth acting on. 0 when ready, 1 when the agent is gone.

    Ready: agent not working, the handoff's last line is HANDOFF COMPLETE, more than `min_commits`
    commits on the branch, a clean worktree and (if given) `must` in the handoff. Codex's sandbox
    leaves an empty read-only `.aws` placeholder; an untracked `.aws` is not dirt.
    """
    base = base or config.default_branch(wt)
    min_commits = int(min_commits)
    idle = 0
    blocked = dirty_said = False
    time.sleep(delay)
    while True:
        status = agent_status(agent)
        if status == "blocked":
            if not blocked:
                print(f"BLOCKED: needs approval (herdr agent read {agent})", flush=True)
            blocked = True
        else:
            blocked = False
        count = git_out(wt, "rev-list", "--count", f"{base}..HEAD").strip()
        commits = int(count) if count.isdigit() else 0
        dirt = [
            line for line in git_out(wt, "status", "--porcelain").splitlines() if line != "?? .aws"
        ]
        done_line = last_line(handoff) == "HANDOFF COMPLETE"
        has_phrase = not must or must in (
            handoff.read_text(encoding="utf-8", errors="replace") if handoff.is_file() else ""
        )
        if status != "working" and done_line and commits > min_commits and has_phrase:
            if not dirt:
                print(f"READY: {commits} commits", flush=True)
                return 0
            if not dirty_said:
                print(f"HANDOFF COMPLETE but worktree dirty: {' '.join(dirt[:3])}", flush=True)
            dirty_said = True
        idle = idle + 1 if status in ("idle", "done") else 0
        if idle == idle_polls:
            print(f"IDLE ~10 min without handoff (commits={commits})", flush=True)
        if status == "gone":
            print("agent gone", flush=True)
            return 1
        time.sleep(interval)


def main(cfg: config.Config, args: list[str]) -> int:
    if args[:1] == ["launch"]:
        return launch(cfg, args[1:])
    if args[:1] == ["watch"] and 4 <= len(args) <= 6:
        try:
            base = config.worker_base(cfg, Path(args[2]))
        except RuntimeError as err:
            return fail(str(err), 1)
        return watch(
            args[1],
            Path(args[2]),
            Path(args[3]),
            *args[4:],
            base=base,
            delay=START_DELAY,
        )
    return fail(USAGE)
