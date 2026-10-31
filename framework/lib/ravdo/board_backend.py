"""Which board backend serves this project, and how core calls it (ADR-0006).

`[board] backend` is "backlog-md" by default: the bundled backend, run in process. Any other name
resolves to `ravdo-board-<name>` through the plugin lookup (project plugin dir, .ravdo/plugins/,
PATH); a value with a slash is a path, relative to the project root. Those run as one subprocess
per verb: `<exe> <verb> [args]`, JSON payload on stdin, JSON result on stdout, exit 0 on success
or 1 with {"error": "..."}. Contract: docs/process/plugins.md.
"""

import json
import subprocess
import sys
from pathlib import Path

from . import backlog_md, config, plugins
from .taskshape import FIELDS  # noqa: F401  (re-exported: the normalized task keys)

DEFAULT = backlog_md.NAME


class BackendError(Exception):
    pass


class Backend:
    def __init__(self, cfg: config.Config, name: str, path: Path, in_process: bool = False):
        self.cfg, self.name, self.path, self.in_process = cfg, name, path, in_process
        self._capabilities: dict | None = None

    def call(self, verb: str, *args: str, payload: dict | None = None) -> dict:
        """Run one verb and return its JSON result; BackendError when it fails."""
        if self.in_process:
            rc, out = backlog_md.handle(self.cfg, verb, list(args), payload)
        else:
            rc, out = self._spawn(verb, list(args), payload)
        if rc:
            raise BackendError(f"board backend {self.name}: {verb}: {out.get('error', 'failed')}")
        return out

    def _spawn(self, verb: str, args: list[str], payload: dict | None) -> tuple[int, dict]:
        if not plugins.executable(self.path):
            raise BackendError(
                f"board backend {self.name}: {self.path} is missing or not executable"
            )
        with plugins.protocol_env(self.cfg) as env:
            try:
                done = subprocess.run(
                    [str(self.path), verb, *args],
                    env=env,
                    capture_output=True,
                    text=True,
                    input=json.dumps(payload or {}),
                    cwd=self.cfg.root,
                    check=False,
                )
            except OSError as err:
                raise BackendError(
                    f"board backend {self.name}: cannot run {self.path}: {err.strerror}"
                ) from None
        try:
            out = json.loads(done.stdout)
        except json.JSONDecodeError:
            detail = (done.stderr or done.stdout).strip()[:300]
            raise BackendError(
                f"board backend {self.name}: {verb}: output is not JSON: {detail}"
            ) from None
        if not isinstance(out, dict):
            raise BackendError(f"board backend {self.name}: {verb}: output is not a JSON object")
        return done.returncode, out

    def capabilities(self) -> dict:
        if self._capabilities is None:
            self._capabilities = self.call("capabilities")
        return self._capabilities

    def has(self, verb: str) -> bool:
        return verb in self.capabilities().get("verbs", [])

    def passthrough(self, extra: list[str]) -> int:
        """`ravdo backlog <extra>`: the backend's own CLI, when it has one."""
        if self.in_process:
            return backlog_md.passthrough(self.cfg, extra)
        if not self.capabilities().get("passthrough"):
            print(f"ravdo: board backend {self.name} has no CLI passthrough", file=sys.stderr)
            return 1
        return plugins.run(self.path, ["cli", *extra], self.cfg)


def resolve(cfg: config.Config) -> Backend:
    value = cfg.get("board", "backend") or DEFAULT
    if value == DEFAULT:
        return Backend(cfg, DEFAULT, plugins.BUNDLED / f"ravdo-board-{DEFAULT}", in_process=True)
    if "/" in value:
        return Backend(cfg, value, plugins.override_path(cfg, value))
    path = plugins.find(f"board-{value}", cfg)
    if path is None:
        raise BackendError(
            f"board backend {value!r}: no ravdo-board-{value} in {plugins.where(cfg)}"
        )
    return Backend(cfg, value, path)


def for_root(root: Path) -> Backend:
    """The backend of the project at `root` (the default when it has no ravdo.toml)."""
    has_config = (root / config.CONFIG_NAME).is_file()
    return resolve(config.load(root) if has_config else config.Config(root, config.DEFAULTS))
