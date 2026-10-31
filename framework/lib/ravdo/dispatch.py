"""The command table (ADR-0005): [commands.override], built-in, project plugins, bundled plugins, PATH."""

import shutil
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass

from . import backlog_create, board, check, config, doctor, init, plugins, privacy_scan, records, telemetry, worker

Handler = Callable[[config.Config | None, list[str]], int]


@dataclass(frozen=True)
class Builtin:
    run: Handler
    needs_project: bool = True  # False: works without a ravdo.toml (cfg may be None)


def cmd_version(cfg: config.Config | None, rest: list[str]) -> int:
    print(init.version())
    return 0


def cmd_config(cfg: config.Config, rest: list[str]) -> int:
    """`ravdo config --json`: the only ravdo.toml parser plugins need."""
    if rest not in ([], ["--json"]):
        print("usage: ravdo config --json", file=sys.stderr)
        return 2
    sys.stdout.write(config.to_json(cfg))
    return 0


def cmd_backlog(cfg: config.Config, extra: list[str]) -> int:
    npx = shutil.which("npx")
    if npx is None:
        print("ravdo: npx (Node.js) is required for the backlog CLI", file=sys.stderr)
        return 1
    version = cfg.get("board", "backlog_version")

    def run() -> int:
        return subprocess.call([npx, "--yes", f"backlog.md@{version}", *extra], cwd=cfg.root)

    if extra[:2] == ["task", "create"] and not any(f in extra[2:] for f in ("-h", "--help")):
        return backlog_create.create(extra[2:], cfg.root, run)
    return run()


def passthrough(name: str) -> Builtin:
    return Builtin(lambda cfg, rest: check.passthrough_main(cfg, name, rest))


BUILTINS: dict[str, Builtin] = {
    "version": Builtin(cmd_version, needs_project=False),
    "init": Builtin(lambda cfg, rest: init.main(rest), needs_project=False),
    "doctor": Builtin(lambda cfg, rest: doctor.main(cfg, frozenset(BUILTINS))),
    "config": Builtin(cmd_config),
    "ready": Builtin(
        lambda cfg, rest: board.main(rest, cfg.root, cfg.get("gates", "debt_label"), cfg.get("gates", "threshold"))
    ),
    "backlog": Builtin(cmd_backlog),
    "records": Builtin(lambda cfg, rest: records.main(rest, cfg.root, cfg.prefix)),
    "telemetry": Builtin(lambda cfg, rest: telemetry.main(rest, cfg)),
    "scan": Builtin(
        lambda cfg, rest: privacy_scan.main(cfg.root, tuple(cfg.get("privacy", "skip_prefixes", default=[])))
    ),
    "check": Builtin(lambda cfg, rest: check.main(cfg, rest)),
    "worker": Builtin(lambda cfg, rest: worker.main(cfg, rest)),
    **{name: passthrough(name) for name in ("format", "lint", "test", "run", "shot")},
}


def dispatch(cmd: str, rest: list[str], cfg: config.Config | None) -> int | None:
    """Run `cmd` from the first place that has it. None: nothing has it. cfg is None outside a project."""
    builtin = BUILTINS.get(cmd)
    if cfg is None:
        if builtin and not builtin.needs_project:
            return builtin.run(None, rest)
        print("ravdo: no ravdo.toml here or above (run init first)", file=sys.stderr)
        return 1
    value = plugins.override(cmd, cfg)
    if value:
        path = plugins.override_path(cfg, value)
        if not path.is_file():
            print(f"ravdo: [commands.override] {cmd} = {value!r}: no such file", file=sys.stderr)
            return 127
        return plugins.run(path, rest, cfg)
    if builtin:
        return builtin.run(cfg, rest)
    path = plugins.find(cmd, cfg)
    return plugins.run(path, rest, cfg) if path else None
