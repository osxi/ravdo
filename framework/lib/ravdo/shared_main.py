"""`[policy] shared_main`: several clones of a project may each have a coordinator (ADR-0012).

Off by default. This module says whether the setting is on and why it cannot be used here.
"""

import subprocess

from . import board_backend, config
from .worker_state import git

KEY = "[policy] shared_main"
VERBS = ("launch", "resume", "finish", "commit")  # what refuses when the setting cannot be used


def enabled(cfg: config.Config) -> bool:
    return cfg.get("policy", "shared_main") is True


def problem(cfg: config.Config) -> str | None:
    """Why the setting cannot be used in this project, as one line; None when it is off or fine."""
    value = cfg.get("policy", "shared_main", default=False)
    if value is False:
        return None
    if value is not True:
        return f"{KEY} must be true or false, got {value!r}"
    # The bundled one by name: a board of your own may keep its tasks in a database on a server.
    if cfg.get("board", "backend") == "sqlite":
        return (
            f"{KEY} does not work with the sqlite board: it is one binary file, which git cannot "
            f"merge. Use {board_backend.DEFAULT} or flat-files, or set it to false"
        )
    if cfg.get("policy", "push_after_integrate") is not True:
        return (
            f"{KEY} needs [policy] push_after_integrate = true: work that is not pushed never "
            "reaches the other coordinators"
        )
    try:
        bases = {cfg.root: config.worker_base(cfg)}
        if cfg.linked:
            bases[cfg.workflow] = config.default_branch(cfg.workflow)
    except (RuntimeError, OSError, subprocess.SubprocessError) as err:
        return f"{KEY}: {err}"
    for repo, base in bases.items():
        if git(repo, "rev-parse", "--verify", "-q", f"{base}@{{upstream}}")[0]:
            return (
                f"{KEY}: branch {base} in {repo} has no upstream to share; push it with "
                f"`git push -u origin {base}`"
            )
    return None
