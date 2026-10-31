"""`ravdo check`: quick framework steps in order, then the project's jobs in parallel."""

import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

from . import board, docs_budget, hotspots, licensing, privacy_scan, records, spelling, telemetry
from .config import Config

CHECK_LOGS = Path("reports/check")


class Job:
    """A shell command run in the background with its output kept in a log file."""

    def __init__(self, root: Path, name: str, cmd: str):
        self.root, self.name, self.cmd = root, name, cmd
        self.log = root / CHECK_LOGS / (re.sub(r"\W+", "-", name).strip("-") + ".log")
        self.proc = None
        self.started = 0.0
        self.rc = None
        self.secs = 0.0

    def start(self) -> None:
        self.log.parent.mkdir(parents=True, exist_ok=True)
        self._out = open(self.log, "w", encoding="utf-8")  # noqa: SIM115
        self.started = time.monotonic()
        self.proc = subprocess.Popen(
            self.cmd,
            shell=True,
            cwd=self.root,
            stdout=self._out,
            stderr=subprocess.STDOUT,
            start_new_session=os.name == "posix",  # so a timeout can kill the children too
        )

    def kill(self) -> None:
        try:
            if os.name == "posix":
                os.killpg(self.proc.pid, 9)
            else:
                self.proc.kill()
        except OSError:
            pass
        self.proc.wait()

    def close(self) -> None:
        self._out.close()


def wait_jobs(jobs: list[Job], timeout: int, limit: int | None = None) -> list[str]:
    """Run the jobs, at most `limit` at once (all when None), printing each as it ends.

    Returns the names that failed. The timeout counts from when a job starts, not from the queue.
    """
    failed: list[str] = []
    queue = list(jobs)
    pending: list[Job] = []
    try:
        while pending or queue:
            while queue and (limit is None or len(pending) < limit):
                job = queue.pop(0)
                job.start()
                pending.append(job)
            for job in list(pending):
                rc = job.proc.poll()
                secs = time.monotonic() - job.started
                if rc is None and secs > timeout:
                    job.kill()
                    rc = -1
                    with open(job.log, "a", encoding="utf-8") as fh:
                        fh.write(f"\ntimed out after {timeout}s\n")
                if rc is None:
                    continue
                job.close()
                job.rc, job.secs = rc, secs
                pending.remove(job)
                if rc == 0:
                    print(f"ok      {job.name} ({secs:.0f}s)", flush=True)
                else:
                    failed.append(job.name)
                    rel = os.path.relpath(job.log, job.root)
                    print(f"== {job.name}: exit {rc} after {secs:.0f}s, log {rel}")
                    print(job.log.read_text(encoding="utf-8", errors="replace"), flush=True)
            time.sleep(0.1)
    except KeyboardInterrupt:  # jobs run in their own sessions: Ctrl-C does not reach them
        for job in pending:
            job.kill()
        raise
    return failed


def command_for(cfg: Config, name: str, full: bool) -> str:
    """The shell command a job name stands for: [commands] first, then [check.extra]."""
    cmds = cfg.get("commands", default={})
    if name == "test" and full and cmds.get("test_full"):
        return cmds["test_full"]
    return cmds.get(name) or cfg.get("check", "extra", default={}).get(name, "")


def quick_steps(cfg: Config) -> list[tuple[str, object]]:
    root = cfg.root
    skip = tuple(cfg.get("privacy", "skip_prefixes", default=[]))
    allow = tuple(e.lower() for e in cfg.get("privacy", "allow_emails", default=[]))
    steps = [
        ("privacy scan", lambda: privacy_scan.main(root, skip, allow)),
        ("records", lambda: records.main(["check"], root, cfg.prefix)),
        (
            "board",
            lambda: board.main(
                [], root, cfg.get("gates", "debt_label"), cfg.get("gates", "threshold")
            ),
        ),
        ("docs budget", lambda: docs_budget.main(cfg)),
    ]
    if cfg.get("licensing", "check"):
        steps.append(("licensing", lambda: licensing.main(root, cfg.get("licensing"))))
    if cfg.get("project", "spelling") == "en-US":
        steps.append(("spelling", lambda: spelling.main(cfg)))
    if cfg.get("hotspots", "files"):
        steps.append(("hotspots", lambda: hotspots.main(cfg)))
    return steps


def parse_args(args: list[str]) -> tuple[bool, int | None, int | None]:
    """(full, timeout, jobs) from `check` arguments; exits 2 on a bad number."""
    vals: dict[str, int] = {}
    for flag, low in (("--timeout", 1), ("--jobs", 1)):
        if flag in args:
            i = args.index(flag)
            try:
                vals[flag] = int(args[i + 1])
                if vals[flag] < low:
                    raise ValueError
            except (IndexError, ValueError):
                sys.exit(f"ravdo: {flag} needs a whole number >= {low}")
    return "--full" in args, vals.get("--timeout"), vals.get("--jobs")


def main(cfg: Config, args: list[str]) -> int:
    full, timeout, jobs = parse_args(args)
    return run(cfg, full=full, timeout=timeout, jobs=jobs)


def record_result(cfg: Config, failed: list[str], full: bool) -> None:
    """Leave the verdict in reports/check/result.json for `ravdo resume` (best effort)."""
    path = cfg.root / CHECK_LOGS / "result.json"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"passed": not failed, "failed": failed, "full": full}) + "\n",
            encoding="utf-8",
        )
    except OSError:
        pass


def run(
    cfg: Config, full: bool = False, timeout: int | None = None, jobs: int | None = None
) -> int:
    start = time.monotonic()
    for name, fn in quick_steps(cfg):
        print(f"== {name}", flush=True)
        if fn() != 0:
            print(f"FAILED: {name}")
            record_result(cfg, [name], full)
            return 1
    names = list(cfg.get("check", "jobs", default=[])) + list(cfg.get("check", "extra", default={}))
    todo = []
    for name in dict.fromkeys(names):
        cmd = command_for(cfg, name, full)
        if cmd:
            todo.append(Job(cfg.root, name, cmd))
        else:
            print(f"skip    {name} (no command in ravdo.toml)")
    cap = f", at most {jobs} at once" if jobs else " in parallel"
    print(f"== {len(todo)} job(s){cap} (logs in {CHECK_LOGS})", flush=True)
    failed = wait_jobs(todo, timeout or cfg.get("check", "timeout"), jobs)
    for job in todo:
        telemetry.record_timing(cfg, job.name, job.secs, job.rc == 0, full)
    for name in failed:
        print(f"FAILED: {name}")
    record_result(cfg, failed, full)
    if failed:
        return 1
    print(f"All checks passed. ({time.monotonic() - start:.0f}s)")
    return 0


def passthrough_main(cfg: Config, name: str, args: list[str]) -> int:
    """`ravdo <name> [--full] [--jobs N] ...`: --jobs N reaches the command as RAVDO_JOBS."""
    full, jobs = "--full" in args, None
    rest = [a for a in args if a != "--full"]
    if "--jobs" in rest:
        jobs = parse_args(rest)[2]
        i = rest.index("--jobs")
        del rest[i : i + 2]
    return passthrough(cfg, name, rest, full, jobs)


def passthrough(
    cfg: Config, name: str, extra: list[str], full: bool = False, jobs: int | None = None
) -> int:
    """Run the command [commands].<name> (test --full uses test_full) with the extra arguments."""
    cmd = command_for(cfg, name, full)
    if not cmd:
        print(f"ravdo: no '{name}' command in ravdo.toml [commands]", file=sys.stderr)
        return 2
    tail = " " + shlex.join(extra) if extra else ""
    env = {**os.environ, "RAVDO_JOBS": str(jobs)} if jobs else None
    return telemetry.timed(
        cfg, name, full, lambda: subprocess.call(cmd + tail, shell=True, cwd=cfg.root, env=env)
    )
