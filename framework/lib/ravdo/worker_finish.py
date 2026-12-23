"""`ravdo worker finish <ID>`: the mechanical half of integration (docs/process/integration.md).

Order: fast-forward a sandboxed worker's branch to its detached HEAD (worker_state.py), stop
when the branch changes the changelog acceptance record and --changelog-reviewed is
not given (RV-263), merge --no-ff, unmerged-path check, format, check --full, record the
check_full outcome, exit the agent, harvest telemetry (and share it when [telemetry] share =
auto), copy the handoff to the main checkout's reports/ (printing its path), remove the worktree,
close the Herdr workspace, commit the board and records changes, then push only when
policy.push_after_integrate is true. Deleting the merged branch needs --delete-branch. The first
failure stops the command with everything after it untouched. After a push it reads the hosted
CI run for the pushed
commit with `gh` (skipped for a board, records or docs-only push); a run it cannot read is
reported as not read, never as a pass, and a red run fails the command.
Judgment stays with the coordinator.
The harvest also refreshes the git-derived outcomes of every stored task (telemetry-store.md).

`ravdo worker close <ID>` is the close-out half alone, for a worker merged by hand: it refuses an
unmerged branch or a dirty worktree, then exits the agent, harvests, keeps the handoff, removes
the worktree, closes the workspace and commits the board and records changes.

`ravdo worker commit <ID>` commits the board and records edits made after the close-out (the CIR,
ticked criteria, Done) and fails when anything else is left uncommitted.

The board and records paths come from each adapter's optional `paths` capability; an adapter
that lists none falls back to FALLBACK_PATHS. They are resolved before anything changes.
"""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import adapter, board_backend, config, records_store, recordshape, worker, worker_state
from .changelog_check import RECORD
from .launcher_herdr import herdr

USAGE = (
    "usage: ravdo worker finish <ID> [--delete-branch] [--changelog-reviewed]   "
    "(run from the main checkout, after the handoff review)\n"
    "usage: ravdo worker close <ID> [--delete-branch]   "
    "(close out a worker whose branch is already merged)\n"
    "usage: ravdo worker commit <ID>   "
    "(commit the board and records edits made after the close-out)"
)
LEFT = (
    "left for you: confirm a user can reach the work from a fresh start (reachability); "
    "commit a CIR only if the handoff says one is needed; file follow-ups with criteria and a "
    "milestone; check off the criteria, write the Final Summary and mark the task Done; then "
    "`.ravdo/ravdo worker commit {task}` commits those board and records edits."
)
CI_WAIT_SECONDS = 900  # how long finish waits for the pushed commit's hosted run
CI_POLL_SECONDS = 15
CI_BAD = {"failure", "timed_out", "startup_failure", "action_required"}
FALLBACK_PATHS = {"board": "backlog", "records": "docs/records"}  # an adapter without `paths`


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


EXIT_WAIT_SECONDS = 30
# Claude's /exit asks first while a background monitor runs; option 1 is the default one.
BACKGROUND_DIALOG = "Background work is running"
EXIT_AND_STOP = re.compile(r"^\s*❯\s*1\.\s*Exit and stop tasks\s*$", re.M)


def answer_background_dialog(name: str) -> bool:
    """Press Enter once when the visible pane is Claude's background-work dialog on option 1.

    "Exit and stop tasks" is right for a finished worker whose worktree is about to go. Any
    other screen (a permission or trust prompt, the cursor on another option) gets no key.
    """
    shown = herdr("agent", "read", name, "--source", "visible")
    if shown.returncode or BACKGROUND_DIALOG not in shown.stdout:
        return False
    if not EXIT_AND_STOP.search(shown.stdout):
        return False
    return herdr("agent", "send-keys", name, "enter").returncode == 0


def workspace_for(root: Path, wt: Path) -> str | None:
    """The Herdr workspace whose worktree is `wt`; None when Herdr shows none.

    Herdr before 0.9.5 puts the path on `workspace list`; 0.9.5 only on `worktree list`.
    """
    done = herdr("workspace", "list")
    if done.returncode:
        raise Stop(f"herdr workspace list failed: {(done.stderr or done.stdout).strip()}")
    target = wt.resolve()
    for item in json.loads(done.stdout)["result"]["workspaces"]:
        path = (item.get("worktree") or {}).get("path")
        if path and Path(path).resolve() == target:
            return item["workspace_id"]
    done = herdr("worktree", "list", "--cwd", str(root))
    if done.returncode:
        return None
    for item in json.loads(done.stdout)["result"].get("worktrees", []):
        if item.get("path") and Path(item["path"]).resolve() == target:
            return item.get("open_workspace_id")
    return None


def exit_agent(name: str) -> subprocess.CompletedProcess:
    """`agent exit`; Herdr 0.9.5 dropped it, so send /exit and wait for the agent to go."""
    done = herdr("agent", "exit", name)
    if not done.returncode or "herdr agent commands" not in done.stdout + done.stderr:
        return done
    gone = subprocess.CompletedProcess(done.args, 0, "", "")
    done = herdr("agent", "prompt", name, "/exit")
    if done.returncode:  # already gone counts as exited
        return gone if "agent_not_found" in done.stdout + done.stderr else done
    answered = False
    for _ in range(EXIT_WAIT_SECONDS):
        got = herdr("agent", "get", name)
        if got.returncode and "agent_not_found" in got.stdout + got.stderr:
            return gone
        if not answered:
            answered = answer_background_dialog(name)
        time.sleep(1)
    return subprocess.CompletedProcess(
        done.args, 1, "", f"still running {EXIT_WAIT_SECONDS}s after /exit"
    )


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


def keep_handoff(cfg: config.Config, task: str, wt: Path) -> None:
    """Copy the worker's handoff into the main checkout's reports/ before the worktree goes.

    The handoff lives in the worktree's ignored reports/, so removing the worktree would delete
    the CIR draft and follow-ups the coordinator still has to copy. A missing handoff is noted.
    """
    rel = Path("reports") / f"{task.lower()}-handoff.md"
    src, dest = wt / rel, cfg.root / rel
    if not src.is_file():
        print(f"note: no handoff at {src}; nothing to keep")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not (dest.exists() and dest.samefile(src)):
        shutil.copyfile(src, dest)
    print(f"ok: kept the handoff at {dest}", flush=True)


def close_out(
    cfg: config.Config, task: str, branch: str, wt: Path, name: str, delete_branch: bool
) -> None:
    """Exit the agent, harvest, keep the handoff, remove the worktree, close the workspace.

    The branch is deleted only on request.
    """
    done = exit_agent(name)
    step(f"exit agent {name}", done.returncode, (done.stderr or done.stdout).strip())
    step("telemetry harvest", run_cli(cfg, "telemetry", "harvest", task))
    if cfg.get("telemetry", "share") == "auto":
        step("telemetry share", run_cli(cfg, "telemetry", "share"))
    workspace = workspace_for(cfg.root, wt)  # look it up while the worktree still exists
    keep_handoff(cfg, task, wt)
    record = worker_state.for_worktree(cfg.root, wt)
    code, text = git_run(cfg.root, "worktree", "remove", str(wt))
    step("remove worktree", code, text)
    if record:
        worker_state.forget(cfg.root, record)
    if delete_branch:
        code, text = git_run(cfg.root, "branch", "-d", branch)
        step(f"delete merged branch {branch}", code, text)
    else:
        print(f"kept branch {branch} (pass --delete-branch to delete it)")
    if workspace:
        done = herdr("workspace", "close", workspace, "--group")
        step(f"close workspace {workspace}", done.returncode, (done.stderr or done.stdout).strip())
    else:
        print("note: no Herdr workspace matched the worktree; nothing to close")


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


def commit_board(
    cfg: config.Config, task: str, paths: list[str], message: str = "Close out {task}"
) -> str:
    """Commit board and records changes in the main checkout; nothing else is ever staged.

    The commit is limited to `paths` (`git commit --only`), so an unrelated edit or an already
    staged file stays out. Whatever remains dirty afterwards is named, not committed, and
    returned.
    """
    paths = [p for p in paths if (cfg.root / p).exists()]  # git rejects a missing pathspec
    if not paths:  # an empty pathspec would mean the whole tree
        print("ok: no board or records paths exist; nothing to commit")
        return git_run(cfg.root, "status", "--porcelain", "--untracked-files=no")[1]
    code, text = git_run(cfg.root, "status", "--porcelain", "--", *paths)
    if code:
        raise Stop(f"git status failed: {text}")
    if text:
        step("stage board and records", git_run(cfg.root, "add", "-A", "--", *paths)[0])
        code, text = git_run(
            cfg.root,
            "commit",
            "--only",
            "-m",
            f"{message.format(task=task)}: board and records",
            "--",
            *paths,
        )
        step("commit board and records", code, text)
    else:
        print("ok: no board or records changes to commit")
    code, rest = git_run(cfg.root, "status", "--porcelain", "--untracked-files=no")
    if rest:
        print(f"left uncommitted outside the board and records:\n{rest}")
    return rest


def pushed_paths(cfg: config.Config, before: str) -> list[str] | None:
    """Paths the push changed since `before` (the upstream tip); None when that is unknown."""
    if not before:
        return None
    code, text = git_run(cfg.root, "diff", "--name-only", before, "HEAD")
    return text.splitlines() if not code else None


def docs_only(changed: list[str] | None, paths: list[str]) -> bool:
    """True when every changed path is under the board, records or a `docs` directory."""
    if not changed:  # unknown or empty: never skip
        return False
    roots = tuple(p.rstrip("/") + "/" for p in paths)
    return all(c.startswith(roots) or "docs" in Path(c).parts[:-1] for c in changed)


def read_ci(cfg: config.Config, sha: str) -> tuple[str, str]:
    """(state, detail) of the hosted CI runs for `sha`, read with `gh`.

    State is passed, failed, canceled or unread. Anything that could not be read (no `gh`, not
    signed in, no run yet, still running at the deadline) is `unread`, never a pass.
    """
    if not shutil.which("gh"):
        return "unread", "gh is not installed"
    deadline = time.monotonic() + CI_WAIT_SECONDS
    why = "no run found for the commit"
    while True:
        try:
            done = subprocess.run(
                ["gh", "run", "list", "--commit", sha, "--limit", "20",
                 "--json", "status,conclusion,url,name"],
                cwd=cfg.root, capture_output=True, text=True, check=False, timeout=120,
            )  # fmt: skip
            runs = json.loads(done.stdout) if not done.returncode else None
        except (OSError, subprocess.SubprocessError, ValueError):
            runs, done = None, None
        if runs is None:
            err = ((done.stderr or done.stdout) if done else "").strip()
            return "unread", f"gh could not list runs: {err.splitlines()[0] if err else 'failed'}"
        bad = [r for r in runs if r.get("conclusion") in CI_BAD]
        if bad:
            return "failed", bad[0].get("url", "")
        if runs and all(r.get("status") == "completed" for r in runs):
            good = [r for r in runs if r.get("conclusion") == "success"]
            if good or all(r.get("conclusion") == "skipped" for r in runs):
                return "passed", runs[0].get("url", "")
            return "canceled", runs[0].get("url", "")
        if runs:
            why = "a run was still going at the deadline"
        if time.monotonic() >= deadline:
            return "unread", why
        time.sleep(CI_POLL_SECONDS)


def report_ci(cfg: config.Config, paths: list[str], before: str) -> str:
    """Print the hosted CI result for the pushed commit; return the state.

    Skips the wait when the push touched only board, records or docs paths (integration.md).
    """
    if docs_only(pushed_paths(cfg, before), paths):
        print("ok: skipped the CI wait: the push touches only board, records or docs paths")
        return "skipped"
    sha = git_run(cfg.root, "rev-parse", "HEAD")[1]
    state, detail = read_ci(cfg, sha)
    if state == "passed":
        print(f"ok: CI passed for {sha[:12]} {detail}".rstrip(), flush=True)
    elif state == "failed":
        print(f"CI failed for {sha[:12]}: {detail}: fix or revert before the next merge")
    elif state == "canceled":
        print(f"CI run was canceled for {sha[:12]} {detail}: superseded, read the newest run")
    else:
        print(f"CI was not read for {sha[:12]}: {detail}; check the hosted run yourself")
    return state


def commit(cfg: config.Config, task: str) -> None:
    """`worker commit`: the board and records edits made after the close-out, nothing else."""
    task, _num, _name = parse_task(cfg, task)
    if commit_board(cfg, task, board_paths(cfg), "Record {task}"):
        raise Stop("the tree is not clean: commit or revert the files named above")


def close(cfg: config.Config, task: str, delete_branch: bool = False) -> None:
    task, _num, name = parse_task(cfg, task)
    branch, wt = find_worker(cfg, task)
    paths = board_paths(cfg)
    worker_state.sync(cfg.root, wt)  # else commits only on a detached HEAD would look merged
    code, text = git_run(cfg.root, "merge-base", "--is-ancestor", branch, "HEAD")
    if code:
        raise Stop(f"{branch} is not merged into the main checkout's HEAD; merge it first")
    code, dirt = git_run(wt, "status", "--porcelain", worker_state.IGNORE)
    if dirt:
        raise Stop(f"the worker worktree is dirty: {dirt.splitlines()[0]}")
    close_out(cfg, task, branch, wt, name, delete_branch)
    commit_board(cfg, task, paths)


def keep_main_task_file(cfg: config.Config, task: str, unmerged: str) -> str:
    """Resolve conflicts confined to task files in main's favor; return the paths still unmerged.

    The coordinator owns task-file edits during a slice (delegation.md); a worker's note there
    is dropped from the merge (it stays on the branch) and the handoff carries the content. A
    branch may carry several tasks, so every conflicted `backlog/tasks/` file is resolved.
    """
    paths = unmerged.splitlines()
    mine = [p for p in paths if p.startswith("backlog/tasks/")]
    if not mine or len(mine) < len(paths):  # another file conflicts: leave the merge open
        return unmerged
    for path in mine:
        step(f"keep main's {path}", git_run(cfg.root, "checkout", "--ours", "--", path)[0])
        step(f"stage {path}", git_run(cfg.root, "add", "--", path)[0])
        print(f"dropped the worker's edits to {path}: workers leave notes in the handoff")
    code, text = git_run(cfg.root, "commit", "--no-edit")
    step("commit the merge", code, text)
    return ""


def check_changelog_record(cfg: config.Config, branch: str, reviewed: bool) -> None:
    """Stop when `branch` changes the acceptance record and nobody says it was reviewed.

    An entry there lets a changed released section pass `check`. The three-dot diff compares the
    branch with the merge base, so a change made on the main checkout alone does not count.
    """
    spec = f"HEAD...{branch}"
    code, text = git_run(
        cfg.root, "diff", "--quiet", "--no-ext-diff", "--no-textconv", spec, "--", RECORD
    )
    if code not in (0, 1):  # 1: the file differs; anything else is not an answer
        raise Stop(f"cannot tell whether {branch} changes {RECORD}: {text}")
    if not code:
        return
    if not reviewed:
        raise Stop(
            f"{branch} changes {RECORD}, which accepts edits of released changelog sections; "
            f"review `git diff {spec} -- {RECORD}`, then rerun with --changelog-reviewed"
        )
    print(f"ok: {RECORD} change reviewed (--changelog-reviewed)", flush=True)


def codex_uncommitted(wt: Path) -> str:
    """Why finish waits on a Codex worktree: read the diff, then commit (delegation.md)."""
    git = f"git -C {shlex.quote(str(wt))}"
    return (
        "the Codex worker left its changes uncommitted. First read the diff before anything runs "
        f"it: `{git} status --short -uall {worker_state.IGNORE}`, "
        f"`{git} diff HEAD {worker_state.IGNORE}` and every untracked file "
        "(.ravdo/docs/process/delegation.md, Outside diffs). Then commit: "
        f"`{git} add <the files you read>`, `{git} commit`, and rerun finish. Delete an untracked "
        "`.aws` (the Codex sandbox's placeholder) rather than committing it"
    )


def finish(
    cfg: config.Config, task: str, delete_branch: bool = False, changelog_reviewed: bool = False
) -> None:
    task, _num, name = parse_task(cfg, task)
    branch, wt = find_worker(cfg, task)
    code, dirt = git_run(cfg.root, "status", "--porcelain", "--untracked-files=no")
    if dirt:
        raise Stop("the main checkout has uncommitted changes; commit or stash them first")
    code, dirt = git_run(wt, "status", "--porcelain", worker_state.IGNORE)
    if dirt:
        if worker.is_codex_worktree(wt) and worker.dirty_entries(dirt):
            raise Stop(codex_uncommitted(wt))
        raise Stop(f"the worker worktree is dirty: {dirt.splitlines()[0]}")
    paths = board_paths(cfg)
    worker_state.sync(cfg.root, wt)  # before anything reads the branch
    check_changelog_record(cfg, branch, changelog_reviewed)

    code, text = git_run(cfg.root, "merge", "--no-ff", "--no-edit", branch)
    unmerged = git_run(cfg.root, "diff", "--name-only", "--diff-filter=U")[1]
    if unmerged:
        unmerged = keep_main_task_file(cfg, task, unmerged)
        code = code if unmerged else 0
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
    close_out(cfg, task, branch, wt, name, delete_branch)
    commit_board(cfg, task, paths)
    state = ""
    if cfg.get("policy", "push_after_integrate") is True:
        before = git_run(cfg.root, "rev-parse", "--verify", "-q", "@{u}")[1]
        code, text = git_run(cfg.root, "push")
        step("push (policy.push_after_integrate)", code, text)
        state = report_ci(cfg, paths, before)
    else:
        print("not pushing: policy.push_after_integrate is not true")
    print(LEFT.format(task=task))
    if state == "failed":
        raise Stop("the hosted CI run failed (see above)")


def main(cfg: config.Config, args: list[str], mode: str = "finish") -> int:
    delete = "--delete-branch" in args
    reviewed = "--changelog-reviewed" in args
    ids = [a for a in args if a not in ("--delete-branch", "--changelog-reviewed")]
    if len(ids) != 1 or (reviewed and mode != "finish"):
        print(f"ravdo: worker: {USAGE}", file=sys.stderr)
        return 2
    try:
        if mode == "commit" and delete:
            print(f"ravdo: worker: {USAGE}", file=sys.stderr)
            return 2
        if mode == "commit":
            commit(cfg, ids[0])
        elif mode == "close":
            close(cfg, ids[0], delete)
        else:
            finish(cfg, ids[0], delete, reviewed)
    except (
        Stop,
        worker_state.Refused,
        OSError,
        subprocess.SubprocessError,
        RuntimeError,
        KeyError,
        ValueError,
    ) as err:
        print(f"ravdo: worker {mode}: {err}; nothing after this step ran", file=sys.stderr)
        return 1
    return 0
