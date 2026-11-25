"""The Done reminder: a task marked Done with no worker attempt may be a coordinator slice.

Advisory only. It prints one line to stderr and never changes the result of the edit it follows.
"""

import sys

from ..config import Config
from . import store


def worker_attempted(cfg: Config, task: str) -> bool:
    """True when a recorded attempt for `task` came from a worker (not the coordinator)."""
    records = store.resolve(cfg).load(store.ATTEMPTS)
    return any(
        rec.get("task") == task and rec.get("source") != "coordinator" for rec in records.values()
    )


def remind(cfg: Config, task: str) -> None:
    """Print the coordinator command when `task` has no worker attempt. Never raises."""
    try:
        if worker_attempted(cfg, task):
            return
    except Exception:  # noqa: BLE001 - a broken telemetry store must not fail the Done edit
        return
    print(
        f"ravdo: {task} has no worker telemetry; if the coordinator did this slice itself, "
        f"record it: .ravdo/ravdo telemetry coordinator {task}",
        file=sys.stderr,
    )
