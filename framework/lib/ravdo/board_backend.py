"""Which board backend serves this project, and how core calls it (ADR-0006, ADR-0007).

`[board] backend` is "backlog-md" by default: the bundled backend, run in process. Any other name
resolves to `ravdo-board-<name>` through the plugin lookup (project plugin dir, .ravdo/plugins/,
PATH); a value with a slash is a path, relative to the project root. Those run on the shared
adapter transport (adapter.py): one subprocess per verb, JSON in and out, exit 0 on success or 1
with {"error": "..."}. Contract: docs/process/plugins.md.
"""

import sys
from pathlib import Path

from . import adapter, backlog_md, config, plugins, recordshape, taskshape
from .taskshape import FIELDS  # noqa: F401  (re-exported: the normalized task keys)

DEFAULT = backlog_md.NAME
TIMEOUT = 120  # seconds per verb; above cli-bridge's own 60s per mapped command
# Result keys core reads, checked on every call (records-sync differs with --check).
RESULTS = {
    "list": {"tasks": list},
    "get": {"task": dict},
    "create": {"task": dict},
    "update-status": {"task": dict},
    "claim": {"task": dict},
    "note": {"task": dict},
    "renumber": {"task": dict, "path": str},
    "validate": {"problems": list},
    "milestones": {"milestones": list},
    "types": {"types": list},
    "snapshot": {"tasks": list, "milestones": list, "problems": list},
    "init": {"created": list},
}


class BackendError(adapter.AdapterError):
    pass


class Backend(adapter.Adapter):
    """The board profile. Negotiation is lazy: `ready` stays one process (snapshot), and
    capabilities are validated where they are consulted (has, passthrough, install, conformance).
    """

    error = BackendError

    def __init__(self, cfg: config.Config, name: str, path: Path, in_process: bool = False):
        super().__init__(
            cfg,
            "board",
            name,
            path,
            required=taskshape.VERBS,
            results=RESULTS,
            extra={"passthrough": bool, "paths": list},
            negotiate=False,
            timeout=TIMEOUT,
        )
        self.in_process = in_process

    @property
    def label(self) -> str:
        return f"board backend {self.name}"

    def exchange(self, verb: str, args: list[str], payload: dict | None) -> tuple[int, dict]:
        if self.in_process:
            return backlog_md.handle(self.cfg, verb, args, payload)
        return super().exchange(verb, args, payload)

    def list_with_paths(self) -> list[tuple[dict, str | None]]:
        """Every task, drafts and archived ones too, with its file where the board names one. Two
        may share an id, as after a merge of two clones (ADR-0012)."""
        out = self.call("list", "--drafts")
        tasks = out["tasks"]
        paths = out.get("paths", [None] * len(tasks))
        if not isinstance(paths, list) or len(paths) != len(tasks):
            raise self.fail("list", "paths must be a list with one entry for each task")
        if bad := [p for p in paths if p is not None and not recordshape.relative_path(p)]:
            raise self.fail("list", f"not a project-relative path: {bad[0]!r}")
        if bad := [problem for task in tasks for problem in taskshape.problems(task)]:
            raise self.fail("list", "; ".join(bad))
        return list(zip(tasks, paths, strict=True))

    def renumber(self, old: str, new: str, path: str, roadmap: str | None) -> str:
        """Give the task in the file `path` the id `new`, and the roadmap id when there is one;
        returns its new path."""
        payload = {"path": path, **({"roadmap": roadmap} if roadmap else {})}
        out = self.call("renumber", old, new, payload=payload)
        if out["task"].get("id") != new:
            raise self.fail("renumber", f"the task has the id {out['task'].get('id')}, not {new}")
        if not recordshape.relative_path(out["path"]):
            raise self.fail("renumber", f"not a project-relative path: {out['path']!r}")
        return out["path"]

    def passthrough(self, extra: list[str], stdin=None) -> int:
        """`ravdo backlog <extra>`: the backend's own CLI, when it has one."""
        if self.in_process:
            return backlog_md.passthrough(self.cfg, extra, stdin)
        if not self.capabilities(complete=False).get("passthrough"):  # a CLI needs no verbs
            print(f"ravdo: board backend {self.name} has no CLI passthrough", file=sys.stderr)
            return 1
        return plugins.run(self.path, ["cli", *extra], self.cfg, stdin, self.home)


def resolve(cfg: config.Config) -> Backend:
    value = cfg.get("board", "backend") or DEFAULT
    if value == DEFAULT:
        return Backend(cfg, DEFAULT, plugins.BUNDLED / f"ravdo-board-{DEFAULT}", in_process=True)
    try:
        name, path = adapter.locate(cfg, "board", value)
    except adapter.AdapterError:
        raise BackendError(
            f"board backend {value!r}: no ravdo-board-{value} in {plugins.where(cfg)}",
            "board",
            code="unavailable",
        ) from None
    return Backend(cfg, name, path)


def for_root(project: config.Project) -> Backend:
    """The backend of a project, given as its Config or a folder (config.of)."""
    return resolve(config.of(project))
