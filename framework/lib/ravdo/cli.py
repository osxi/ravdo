"""The `ravdo` command line."""

import shutil
import subprocess
import sys
from pathlib import Path

from . import backlog_create, board, check, config, init, privacy_scan, records, telemetry

PASSTHROUGH = ("format", "lint", "test", "run", "shot")
USAGE = """usage: ravdo <command> [args]

  init [dir] --self       set up the ravdo repo itself as a ravdo project
  doctor                  check tools and configuration
  ready [--lane X]        the ready list from the board (fails on board problems)
  backlog <args>          the Backlog.md CLI at the pinned version (needs npx)
  records sync|check|new <adr|cdr|cir> <title>
  check [--full] [--timeout S]
  format | lint | test [--full] | run | shot     run the command in ravdo.toml [commands]
  telemetry harvest|outcome|report   worker telemetry (see `ravdo telemetry`)
  scan                    privacy scan
  version
"""


def cmd_doctor(cfg: config.Config) -> int:
    bad = 0

    def line(ok: bool, text: str, required: bool = True) -> None:
        nonlocal bad
        print(("ok      " if ok else ("MISSING " if required else "missing ")) + text)
        bad += (not ok) and required

    line(sys.version_info >= (3, 11), f"python {sys.version.split()[0]} (needs 3.11+)")
    line(shutil.which("git") is not None, "git")
    line(shutil.which("npx") is not None, "npx (Node.js; only for `ravdo backlog`)", required=False)
    line((cfg.root / ".ravdo").exists(), ".ravdo (the framework folder)")
    line(bool(cfg.get("project", "name")), f"project name {cfg.get('project', 'name')!r}")
    for name, cmd in cfg.get("commands", default={}).items():
        if cmd:
            exe = cmd.split()[0]
            line(shutil.which(exe) is not None, f"commands.{name}: {exe}", required=False)
    if cfg.is_self:
        print("ok      self-hosted (managed files are the working tree)")
    print("doctor: clean" if not bad else f"doctor: {bad} problem(s)")
    return 1 if bad else 0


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


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(USAGE)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "version":
        print(init.version())
        return 0
    if cmd == "init":
        return init.main(rest)
    root = config.find_root()
    if root is None:
        print("ravdo: no ravdo.toml here or above (run init first)", file=sys.stderr)
        return 1
    cfg = config.load(root)
    if cmd == "doctor":
        return cmd_doctor(cfg)
    if cmd == "ready":
        return board.main(rest, root, cfg.get("gates", "debt_label"), cfg.get("gates", "threshold"))
    if cmd == "backlog":
        return cmd_backlog(cfg, rest)
    if cmd == "records":
        return records.main(rest, root, cfg.prefix)
    if cmd == "telemetry":
        return telemetry.main(rest, cfg)
    if cmd == "scan":
        skip = tuple(cfg.get("privacy", "skip_prefixes", default=[]))
        return privacy_scan.main(root, skip)
    if cmd == "check":
        timeout = int(rest[rest.index("--timeout") + 1]) if "--timeout" in rest else None
        return check.run(cfg, full="--full" in rest, timeout=timeout)
    if cmd in PASSTHROUGH:
        full = "--full" in rest
        return check.passthrough(cfg, cmd, [a for a in rest if a != "--full"], full)
    print(f"ravdo: unknown command {cmd!r}\n{USAGE}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
