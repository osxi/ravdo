"""Serialize task creation and refuse roadmap ids already reserved on this board."""

import contextlib
import sys
import time
from pathlib import Path

from . import board


def title_from(args: list[str]) -> str | None:
    """Backlog's create options take one value except these boolean flags."""
    flags = {"--plain", "--draft", "--no-dod-defaults"}
    index = 0
    while index < len(args):
        arg = args[index]
        if arg == "--":
            return args[index + 1] if index + 1 < len(args) else None
        if not arg.startswith("-"):
            return arg
        index += 1 if arg in flags or "=" in arg else 2
    return None


@contextlib.contextmanager
def create_lock(root: Path):
    # Atomic mkdir works on every supported OS. Keep the lock through the CLI write;
    # locking only the lookup would let two callers both accept the same id.
    lock = root / "backlog/.roadmap-create.lock"
    deadline = time.monotonic() + 60
    while True:
        try:
            lock.mkdir()
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise TimeoutError(f"task create lock is busy: {lock.name}") from None
            time.sleep(0.05)
    try:
        yield
    finally:
        lock.rmdir()


def create(args: list[str], root: Path, run) -> int:
    title = title_from(args)
    if title is None:
        print("task create requires an explicit title with a roadmap id", file=sys.stderr)
        return 1
    rid = board.roadmap_id(title)
    if rid is None:
        print("task create title must start with a roadmap id, e.g. [EN-075]", file=sys.stderr)
        return 1
    try:
        with create_lock(root):
            owners = [
                task["id"]
                for task in board.load(root, include_drafts=True).values()
                if board.roadmap_id(task.get("title", "")) == rid
            ]
            if owners:
                print(f"roadmap id {rid} is already used by {', '.join(owners)}", file=sys.stderr)
                return 1
            return run()
    except TimeoutError as error:
        print(str(error), file=sys.stderr)
        return 1
