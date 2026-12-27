"""Dispatch worker commands."""

import subprocess
from pathlib import Path

from . import (
    adapter,
    approvals,
    config,
    modules,
    monitor,
    notifier,
    shared_main,
    worker_launch,
    worker_sandbox,
    worker_state,
    worker_traces,
)


def main(cfg: config.Config, args: list[str]) -> int:
    try:
        worker_state.guard(cfg.root)
    except worker_state.Refused as err:
        return worker_launch.fail(str(err), 1)
    worker_traces.warn(cfg.root)
    if args[:2] == ["notifier", "conformance"]:
        from . import notifier_conformance

        return notifier_conformance.main(cfg, args[2:])
    if args[:2] == ["monitor", "conformance"]:
        from . import monitor_conformance

        return monitor_conformance.main(cfg, args[2:])
    if args[:1] == ["conformance"]:
        from . import launcher_conformance

        return launcher_conformance.main(cfg, args[1:])
    refusal = shared_main.problem(cfg) if args[:1] and args[0] in shared_main.VERBS else None
    if refusal:
        return worker_launch.fail(refusal, 1)
    modules.load_all()  # `finish` lands other versions of these files, and `watch` runs for hours
    if args[:1] == ["finish"]:
        from . import worker_finish

        return worker_finish.main(cfg, args[1:])
    if args[:1] == ["close"]:
        from . import worker_finish

        return worker_finish.main(cfg, args[1:], "close")
    if args[:1] == ["commit"]:
        from . import worker_finish

        return worker_finish.main(cfg, args[1:], "commit")
    if args[:1] == ["refresh"]:
        from . import worker_refresh

        return worker_refresh.main(cfg, args[1:])
    if args[:1] == ["prepare"]:
        return worker_sandbox.main(cfg, args[1:])
    if args[:1] == ["launch"]:
        return worker_launch.launch(cfg, args[1:])
    if args[:1] and args[0] in ("resume", "read", "send"):
        from . import worker_resume

        return worker_resume.main(cfg, args[0], args[1:])
    if args[:1] == ["approve"]:
        return approvals.main(cfg, args[1:])
    if args[:1] == ["watch"] and 4 <= len(args) <= 6:
        try:
            notifier.resolve(cfg)  # Fail a missing selection before probing Git or waiting.
            monitor.resolve(cfg, Path(args[2]))
            base = config.worker_base(cfg, Path(args[2]))
            return worker_launch.watch(
                cfg,
                args[1],
                Path(args[2]),
                Path(args[3]),
                *args[4:],
                base=base,
                delay=worker_launch.START_DELAY,
            )
        except (
            adapter.AdapterError,
            worker_state.Refused,
            RuntimeError,
            OSError,
            ValueError,
            subprocess.SubprocessError,
        ) as err:
            return worker_launch.fail(str(err), 1)
    return worker_launch.fail(worker_launch.USAGE)
