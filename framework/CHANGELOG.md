# Changelog

Newest release first. One `## <version>` section per release; name every changed
ravdo.toml key. The shape check in `config_shape.py` enforces this.

## 0.1.0
- First tagged release; later upgrades start from this tag. No ravdo.toml keys changed since
  0.0.1, and there are no migrations yet.
- Install and upgrade: `ravdo init` for any directory, with stack detection and generic, Rust and
  Go presets; `ravdo setup`; `ravdo upgrade` with lock, hashes, migrations and changelog;
  `doctor`.
- Board and records: Backlog.md, flat-file and CLI-bridge board backends behind one conformance
  suite; ADR/CDR/CIR records with a synced index; `ready`, `resume`, `handoff` and `--brief` views.
- Check: one gate (`check --jobs N`, `--full`) with privacy scan, leak check, spelling, hotspot and
  docs budgets, licensing, and a result line that names skipped gates.
- Workers: `worker launch|watch|approve|finish|close` for Claude and Codex workers on Herdr,
  including the main-workspace pick on Herdr 0.9.5; pluggable launcher, monitor and notifier.
- Telemetry: harvest, outcomes, report, user store and `share`, and `suggest` for the approval
  table.
- Process playbooks: delegation, worker contract, gates, kickoff, wave, integration, lessons,
  licensing.

## 0.0.1
- Initial release.
