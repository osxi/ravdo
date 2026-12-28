"""`ravdo worker finish <ID>`: the mechanical half of integration (docs/process/integration.md).

Order: fast-forward a sandboxed worker's branch to its detached HEAD (worker_state.py), stop
when the branch changes the changelog acceptance record and --changelog-reviewed is
not given (RV-263), merge, format and check --full in a temporary worktree and fast-forward the main
checkout to the commit that passed (worker_land.py; a failure leaves the base branch where it was
and is recorded too),
record the check_full outcome, exit the agent, harvest telemetry (and share it when [telemetry]
share = auto), copy the handoff to the main checkout's reports/ (printing its path), remove the
worktree, have the launcher close its workspace, commit the board and records changes, then push
only when policy.push_after_integrate is true. Deleting the merged branch needs --delete-branch.
The first failure stops the command with everything after it untouched. After a push it reads the
hosted CI run for the pushed commit with `gh` (skipped for a board, records or docs-only push); a
run it cannot read is reported as not read, never as a pass, and a red run fails the command.
Judgment stays with the coordinator.
The harvest also refreshes the git-derived outcomes of every stored task (telemetry-store.md).

`ravdo worker close <ID>` is the close-out half alone, for a worker merged by hand: it refuses an
unmerged branch or a dirty worktree, then exits the agent, harvests, keeps the handoff, removes
the worktree, closes the workspace and commits the board and records changes.

`ravdo worker commit <ID>` commits the board and records edits made after the close-out (the CIR,
ticked criteria, Done) and fails when anything else is left uncommitted.

The board and records paths come from each adapter's optional `paths` capability; an adapter
that lists none falls back to FALLBACK_PATHS. They are resolved before anything changes.

With a separate workflow repository (ADR-0009) finish pushes the code right after the check, and
commits and pushes the board and records there after the close-out. A second run after a stop does
what is left, also when the worktree is already gone.

With `[policy] shared_main` (ADR-0012) finish fetches before anything else, lands and pushes the
slice on the remote branch in one step, and pushes the board commit after the close-out the same way
(worker_shared_land.py). `worker commit` pushes its commit like that too. With a separate workflow
repository both remotes are fetched first, and the board goes to that repository's own.
"""

import json
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import (
    adapter,
    board_backend,
    config,
    install,
    launcher,
    monitor,
    record_links,
    shared_main,
    worker_claim,
    worker_common,
    worker_land,
    worker_linked,
    worker_shared_land,
    worker_slots,
    worker_state,
)
from .changelog_check import RECORD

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


def worker_launcher(cfg: config.Config, wt: Path) -> launcher.Launcher:
    """The launcher that holds this worker, found before anything changes, and refused when neither
    it nor a monitor the project chose could tell that the agent has ended."""
    try:
        selected = launcher.resolve(cfg, wt)
        known = selected.has("stop") or cfg.get("worker", "monitor") is not None
    except adapter.AdapterError as err:
        raise shared_main.Stop(str(err)) from None
    if not known:
        raise shared_main.Stop(
            f"launcher {selected.name} does not list `stop` and no [worker] monitor is set, so "
            "nothing can tell that the agent has ended. Add one of them "
            "(.ravdo/docs/process/worker-launchers.md); nothing was changed"
        )
    return selected


def exit_agent(cfg: config.Config, selected, task: str, name: str, wt: Path) -> str:
    """End the agent through its launcher; returns what that launcher must close afterwards.

    A launcher without `stop` cannot say that its agent ended, so only a monitor the project chose
    for it can: a worktree is never removed under an agent that may still work in it.
    """
    req = {"worker": name, "worktree": str(wt.resolve())}
    label = f"exit agent {name}"
    try:
        if selected.has("stop"):
            resource = selected.call("stop", payload=req).get("resource", "")
            worker_common.step(label, 0)
            return resource
        status = monitor.resolve(cfg, wt).call("status", payload=req)["status"]
    except adapter.AdapterError as err:
        raise shared_main.Stop(f"{label} failed: {err}") from None
    if status != "gone":
        raise shared_main.Stop(
            f"{label} failed: launcher {selected.name} does not list `stop` and the monitor says "
            f"{name} is {status}. End the agent yourself, then run `worker close {task}`"
        )
    worker_common.step(f"{label} (already gone)", 0)
    return ""


def close_out(
    cfg: config.Config,
    task: str,
    branch: str,
    wt: Path,
    name: str,
    delete_branch: bool,
    selected,
    progress: dict | None = None,
) -> None:
    """Exit the agent, harvest, keep the handoff, remove the worktree, close what the launcher
    left open (a Herdr workspace).

    The branch is deleted only on request. `progress` is the record that a second run goes by once
    the worktree is gone (worker_linked.py).
    """
    resource = exit_agent(cfg, selected, task, name, wt)
    worker_common.step(
        "telemetry harvest", worker_common.run_cli(cfg, "telemetry", "harvest", task)
    )
    if cfg.get("telemetry", "share") == "auto":
        worker_common.step("telemetry share", worker_common.run_cli(cfg, "telemetry", "share"))
    keep_handoff(cfg, task, wt)
    if progress is not None:
        progress |= {"worktree": str(wt.resolve()), "resource": resource}
        progress["delete_branch"] = delete_branch
        worker_linked.save(cfg, progress)
    code, text = worker_common.git_run(cfg.root, "worktree", "remove", str(wt))
    worker_common.step("remove worktree", code, text)
    after_removal(cfg, branch, wt, delete_branch)
    close_resource(selected, wt, name, resource)
    if progress is not None:
        resource_closed(cfg, progress)


def resource_closed(cfg: config.Config, progress: dict) -> None:
    """A second run must not close it again: its id may be another worker's by then."""
    progress["resource"] = ""
    worker_linked.save(cfg, progress)


def after_removal(cfg: config.Config, branch: str, wt: Path, delete_branch: bool) -> None:
    """Forget the worker, and delete its branch on request."""
    record = worker_state.for_worktree(cfg.root, wt)
    if record:
        worker_state.forget(cfg.root, record)
    worker_state.drop(cfg.root, branch)  # an unsandboxed headless worker has only this folder
    worker_slots.forget(cfg, branch)
    if delete_branch:
        code, text = worker_common.git_run(cfg.root, "branch", "-d", branch)
        worker_common.step(f"delete merged branch {branch}", code, text)
    else:
        print(f"kept branch {branch} (pass --delete-branch to delete it)")


def close_resource(selected, wt: Path, name: str, resource: str) -> None:
    """Close what the launcher left open."""
    req = {"worker": name, "worktree": str(wt.resolve()), "resource": resource}
    if resource and selected.has("close"):
        try:
            selected.call("close", payload=req)
        except adapter.AdapterError as err:
            raise shared_main.Stop(f"close {resource} failed: {err}") from None
        worker_common.step(f"close {resource}", 0)
    else:
        print(f"note: launcher {selected.name} left nothing open to close")


def commit_board(
    cfg: config.Config, task: str, paths: list[str], message: str = "Close out {task}"
) -> str:
    """Commit board and records changes in the workflow folder (the main checkout, unless the
    project is linked to another repository); nothing else is ever staged.

    The commit is limited to `paths` (`git commit --only`), so an unrelated edit or an already
    staged file stays out. Whatever remains dirty afterwards, in either repository, is named, not
    committed, and returned. Record links are brought up to date and never committed.
    """
    home = cfg.workflow
    untrack_links(home)
    record_links.make(cfg, missing_only=False)
    paths = [p for p in paths if (home / p).exists()]  # git rejects a missing pathspec
    if not paths:  # an empty pathspec would mean the whole tree
        print("ok: no board or records paths exist; nothing to commit")
        return uncommitted(cfg)
    code, text = worker_common.git_run(home, "status", "--porcelain", "--", *paths)
    if code:
        raise shared_main.Stop(f"git status failed: {text}")
    if text:
        worker_common.step(
            "stage board and records", worker_common.git_run(home, "add", "-A", "--", *paths)[0]
        )
        code, text = worker_common.git_run(
            home,
            "commit",
            "--only",
            "-m",
            f"{message.format(task=task)}: board and records",
            "--",
            *paths,
        )
        worker_common.step("commit board and records", code, text)
    else:
        print("ok: no board or records changes to commit")
    rest = uncommitted(cfg)
    if rest:
        print(f"left uncommitted outside the board and records:\n{rest}")
    return rest


def untrack_links(home: Path) -> None:
    """Take out of git the record links that a merge by hand brought back. A commit of its own,
    because `git commit --only` would add again what is still on disk."""
    links = record_links.tracked(home)
    if not links:
        return
    try:
        install.commit(home, [], "Stop tracking the record links", links)
    except install.Refused as err:
        raise shared_main.Stop(f"cannot take the record links out of git: {err}") from None
    print(f"ok: took {len(links)} record links out of git; they stay on disk")


def uncommitted(cfg: config.Config) -> str:
    """The tracked files with changes, in both repositories of a linked project."""
    found = []
    for repo in dict.fromkeys((cfg.root, cfg.workflow)):
        text = worker_common.git_run(repo, "status", "--porcelain", "--untracked-files=no")[1]
        if text:
            found.append(f"in {repo}:\n{text}" if cfg.linked else text)
    return "\n".join(found)


def note_commit(cfg: config.Config, task: str, commit: str) -> None:
    """Name the code commit on the task, once: the merge message does not name the task."""
    note = f"Shipped in code commit {commit}."
    try:
        backend = board_backend.resolve(cfg)
        if note in (backend.call("get", task)["task"].get("body") or ""):
            return
        if "note" in backend.capabilities(complete=False)["verbs"]:
            backend.call("note", task, note)
            return
        edit = ["task", "edit", task, "--append-notes", note]
        rc = backend.passthrough(edit, stdin=subprocess.DEVNULL)
        why = f"the board's task edit exited {rc}" if rc else ""
    except (adapter.AdapterError, OSError) as err:
        why = str(err)
    if why:
        print(
            f'ravdo: worker: could not note the code commit on {task} ({why}); add "{note}" to '
            "the task yourself",
            file=sys.stderr,
        )


def settle(cfg: config.Config, task: str, paths: list[str], progress: dict) -> None:
    """The half of a finish or close that comes after the worker is closed out: the board.

    With a shared main branch it is committed only while that branch is checked out: a second run
    may come from another one, and the board would stay there.
    """
    if cfg.linked and not (shared_main.enabled(cfg) and progress.get("pushed")):
        settle_workflow(cfg, task, paths, progress)
        return
    bench = worker_shared_land.BoardBench(cfg, task, paths, progress.get("workflow", ""))
    bench.tip()
    if cfg.linked:
        note_commit(cfg, task, progress["commit"])
    commit_board(cfg, task, paths)
    worker_shared_land.publish(bench)


def settle_workflow(cfg: config.Config, task: str, paths: list[str], progress: dict) -> None:
    """The workflow repository's half: note the code commit, commit, and push what was pushed.

    The board is pushed only when this work's code was, so it is never ahead of the code.
    """
    note_commit(cfg, task, progress["commit"])
    commit_board(cfg, task, paths)
    if not progress.get("pushed"):
        print(f"not pushed: when you push, push the code first, then {cfg.workflow}")
    elif not worker_common.git_run(cfg.workflow, "remote")[1]:
        print(f"not pushing the workflow: {cfg.workflow} has no remote")
    else:
        code, text = worker_common.git_run(cfg.workflow, "push")
        worker_common.step("push the workflow", code, text)


def unfinished(cfg: config.Config, task: str) -> dict | None:
    """The record of a stopped finish or close whose worktree is gone, unless the task has a
    worker again."""
    progress = worker_linked.load(cfg, task)
    if progress is None or Path(progress["worktree"]).exists():
        return None
    try:
        return None if worker_common.find_worker(cfg, task)[1].exists() else progress
    except shared_main.Stop:
        return progress


def complete(cfg: config.Config, task: str, name: str, progress: dict, delete_branch: bool) -> str:
    """What a stopped finish or close left to do after the worktree was removed: its CI state."""
    branch, wt = progress["branch"], Path(progress["worktree"])
    print(f"{branch} is already merged and its worktree removed; doing what is left")
    paths = worker_common.board_paths(cfg)
    delete_branch = delete_branch or progress.get("delete_branch") is True
    if worker_common.git_run(cfg.root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}")[0]:
        delete_branch = False  # done the last time
    after_removal(cfg, branch, wt, delete_branch)
    resource = progress.get("resource")
    if resource:  # it may be closed already, and it must not hold up the board
        try:
            close_resource(launcher.resolve(cfg, wt), wt, name, resource)
            resource_closed(cfg, progress)
        except (shared_main.Stop, adapter.AdapterError) as err:
            print(f"note: {err}; close it yourself if it is still open")
    settle(cfg, task, paths, progress)
    return read_pushed(cfg, progress, paths)


def read_pushed(cfg: config.Config, progress: dict, paths: list[str]) -> str:
    """The CI state of the pushed code, and the end of the record."""
    state = ""
    if progress.get("pushed"):
        board = [] if cfg.linked else paths
        state = report_ci(cfg, board, progress.get("before", ""), progress["pushed"])
    worker_linked.clear(cfg, progress["task"])
    return state


def pushed_paths(cfg: config.Config, before: str, sha: str = "HEAD") -> list[str] | None:
    """Paths the push changed since `before` (the upstream tip); None when that is unknown."""
    if not before:
        return None
    code, text = worker_common.git_run(cfg.root, "diff", "--name-only", before, sha)
    return text.splitlines() if not code else None


def docs_only(changed: list[str] | None, paths: list[str]) -> bool:
    """True when every changed path is a board or records file, or in a `docs` directory."""
    if not changed:  # unknown or empty: never skip
        return False
    roots = tuple(p.rstrip("/") + "/" for p in paths)
    return all(c in paths or c.startswith(roots) or "docs" in Path(c).parts[:-1] for c in changed)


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
            # One workflow's success says nothing about another whose run was canceled.
            passed = {r.get("name") for r in good}
            canceled = "cancel" + "led"  # the spelling gh reports
            lost = [r for r in runs if r.get("conclusion") == canceled]
            lost = [r for r in lost if r.get("name") not in passed]
            if lost:
                return "canceled", lost[0].get("url", "")
            if good or all(r.get("conclusion") == "skipped" for r in runs):
                return "passed", runs[0].get("url", "")
            return "canceled", runs[0].get("url", "")
        if runs:
            why = "a run was still going at the deadline"
        if time.monotonic() >= deadline:
            return "unread", why
        time.sleep(CI_POLL_SECONDS)


def report_ci(cfg: config.Config, paths: list[str], before: str, sha: str = "") -> str:
    """Print the hosted CI result for the pushed commit (default HEAD); return the state.

    Skips the wait when the push touched only board, records or docs paths (integration.md).
    """
    if docs_only(pushed_paths(cfg, before, sha or "HEAD"), paths):
        print("ok: skipped the CI wait: the push touches only board, records or docs paths")
        return "skipped"
    sha = sha or worker_common.git_run(cfg.root, "rev-parse", "HEAD")[1]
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
    """`worker commit`: the board and records edits made after the close-out, nothing else.

    With a shared main branch it also pushes them, and what an earlier run could not push.
    """
    task, _num, _name = worker_common.parse_task(cfg, task)
    need_workflow(cfg)
    paths, shared = worker_common.board_paths(cfg), shared_main.enabled(cfg)
    if shared:
        bench = worker_shared_land.BoardBench(cfg, task, paths)
        bench.tip()
    rest = commit_board(cfg, task, paths, "Record {task}")
    if shared:
        worker_shared_land.publish(bench)
        worker_claim.forget_released(cfg, task)
    if rest:
        raise shared_main.Stop("the tree is not clean: commit or revert the files named above")


def need_workflow(cfg: config.Config) -> None:
    """Stop before anything changes when the workflow repository cannot take the commits."""
    problem = worker_linked.problem(cfg)
    if problem:
        raise shared_main.Stop(problem)


def start_progress(cfg: config.Config, task: str, branch: str) -> dict:
    """The record of this close-out, with the code commit also in telemetry: harvest finds a merge
    by the task id in its subject, and a linked project's has none."""
    commit = worker_linked.shipped_in(cfg, branch)
    worker_common.step(
        "telemetry outcome merged",
        worker_common.run_cli(
            cfg, "telemetry", "outcome", task, "merged", commit[:40]
        ),  # it takes no longer id
    )
    return new_record(task, branch, commit)


def new_record(task: str, branch: str, commit: str) -> dict:
    return {"task": task, "branch": branch, "worktree": "", "commit": commit}


def close(cfg: config.Config, task: str, delete_branch: bool = False) -> None:
    task, _num, name = worker_common.parse_task(cfg, task)
    need_workflow(cfg)
    left = unfinished(cfg, task)
    if left:
        complete(cfg, task, name, left, delete_branch)
        return
    branch, wt = worker_common.find_worker(cfg, task)
    paths, selected = worker_common.board_paths(cfg), worker_launcher(cfg, wt)
    worker_state.sync(cfg.root, wt)  # else commits only on a detached HEAD would look merged
    code, text = worker_common.git_run(cfg.root, "merge-base", "--is-ancestor", branch, "HEAD")
    if code:
        raise shared_main.Stop(
            f"{branch} is not merged into the main checkout's HEAD; merge it first"
        )
    code, dirt = worker_common.git_run(wt, "status", "--porcelain", worker_state.IGNORE)
    if dirt:
        raise shared_main.Stop(f"the worker worktree is dirty: {dirt.splitlines()[0]}")
    progress = start_progress(cfg, task, branch) if cfg.linked else None
    close_out(cfg, task, branch, wt, name, delete_branch, selected, progress)
    if progress is None:
        commit_board(cfg, task, paths)
        return
    settle_workflow(cfg, task, paths, progress)
    worker_linked.clear(cfg, task)


def check_changelog_record(cfg: config.Config, branch: str, reviewed: bool) -> None:
    """Stop when `branch` changes the acceptance record and nobody says it was reviewed.

    An entry there lets a changed released section pass `check`. The three-dot diff compares the
    branch with the merge base, so a change made on the main checkout alone does not count.
    """
    spec = f"HEAD...{branch}"
    code, text = worker_common.git_run(
        cfg.root, "diff", "--quiet", "--no-ext-diff", "--no-textconv", spec, "--", RECORD
    )
    if code not in (0, 1):  # 1: the file differs; anything else is not an answer
        raise shared_main.Stop(f"cannot tell whether {branch} changes {RECORD}: {text}")
    if not code:
        return
    if not reviewed:
        raise shared_main.Stop(
            f"{branch} changes {RECORD}, which accepts edits of released changelog sections; "
            f"review `git diff {spec} -- {RECORD}`, then rerun with --changelog-reviewed"
        )
    print(f"ok: {RECORD} change reviewed (--changelog-reviewed)", flush=True)


def codex_uncommitted(cfg: config.Config, wt: Path) -> str:
    """Why finish waits on a Codex worktree: read the diff, then commit (delegation.md)."""
    git = f"git -C {shlex.quote(str(wt))}"
    names = f". In the message, {worker_linked.NO_NAMES}" if cfg.linked else ""
    return (
        "the Codex worker left its changes uncommitted. First read the diff before anything runs "
        f"it: `{git} status --short -uall {worker_state.IGNORE}`, "
        f"`{git} diff HEAD {worker_state.IGNORE}` and every untracked file "
        "(.ravdo/docs/process/delegation.md, Outside diffs). Then commit: "
        f"`{git} add <the files you read>`, `{git} commit`, and rerun finish. Delete an untracked "
        f"`.aws` (the Codex sandbox's placeholder) rather than committing it{names}"
    )


def finish(
    cfg: config.Config, task: str, delete_branch: bool = False, changelog_reviewed: bool = False
) -> None:
    """Land the worker's branch, close the worker out and commit the board.

    Where the board is pushed by itself, in a linked project or with a shared main branch, the code
    goes first: a stop in between leaves the board behind the code, never ahead of it.
    """
    task, _num, name = worker_common.parse_task(cfg, task)
    need_workflow(cfg)
    shared = shared_main.enabled(cfg)
    if shared:
        for repo, base in shared_main.bases(cfg).items():
            shared_main.fetch(repo, base)
    left = unfinished(cfg, task)
    if left:
        report_end(task, complete(cfg, task, name, left, delete_branch))
        return
    branch, wt = worker_common.find_worker(cfg, task)
    code, dirt = worker_common.git_run(cfg.root, "status", "--porcelain", "--untracked-files=no")
    if dirt:
        raise shared_main.Stop(
            "the main checkout has uncommitted changes; commit or stash them first"
        )
    code, dirt = worker_common.git_run(wt, "status", "--porcelain", worker_state.IGNORE)
    if dirt:
        if worker_common.is_codex_worktree(wt) and worker_common.dirty_entries(dirt):
            raise shared_main.Stop(codex_uncommitted(cfg, wt))
        raise shared_main.Stop(f"the worker worktree is dirty: {dirt.splitlines()[0]}")
    paths, selected = worker_common.board_paths(cfg), worker_launcher(cfg, wt)
    worker_state.sync(cfg.root, wt)  # before anything reads the branch
    check_changelog_record(cfg, branch, changelog_reviewed)

    landed = {}
    if shared:
        workflow = worker_shared_land.BoardBench(cfg, task, paths).tip()
        landed = worker_shared_land.land(cfg, task, branch, paths)
        landed |= {"workflow": workflow} if cfg.linked else {}
    else:
        worker_land.land(cfg, task, branch, paths)
    worker_common.step(
        "telemetry outcome check_full",
        worker_common.run_cli(cfg, "telemetry", "outcome", task, "check_full", "true"),
    )
    if cfg.linked or shared:
        if cfg.linked:
            progress = start_progress(cfg, task, branch)
        else:
            progress = new_record(task, branch, worker_linked.shipped_in(cfg, branch))
        progress |= landed or push_code(cfg)
        close_out(cfg, task, branch, wt, name, delete_branch, selected, progress)
        settle(cfg, task, paths, progress)
        report_end(task, read_pushed(cfg, progress, paths))
        return
    close_out(cfg, task, branch, wt, name, delete_branch, selected)
    commit_board(cfg, task, paths)
    pushed = push_code(cfg)
    report_end(task, report_ci(cfg, paths, pushed["before"]) if pushed else "")


def push_code(cfg: config.Config) -> dict:
    """Push the checked-out branch when the policy says so: its upstream `before` and the `pushed`
    commit, or nothing."""
    if cfg.get("policy", "push_after_integrate") is not True:
        print("not pushing: policy.push_after_integrate is not true")
        return {}
    before = worker_common.git_run(cfg.root, "rev-parse", "--verify", "-q", "@{u}")[1]
    code, text = worker_common.git_run(cfg.root, "push")
    worker_common.step("push (policy.push_after_integrate)", code, text)
    return {"before": before, "pushed": worker_common.git_run(cfg.root, "rev-parse", "HEAD")[1]}


def report_end(task: str, ci: str) -> None:
    print(LEFT.format(task=task))
    if ci == "failed":
        raise shared_main.Stop("the hosted CI run failed (see above)")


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
        shared_main.Stop,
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
