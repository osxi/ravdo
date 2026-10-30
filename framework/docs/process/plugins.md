# Plugins and overrides

Any `ravdo` command can be an executable in any language (ADR-0005), the way `git foo` runs
`git-foo`. Use it to add a command, or to replace a built-in one without touching the rest.

## Where ravdo looks

`ravdo <cmd> [args]` runs the first match:

1. **Override**: `[commands.override] <cmd> = "<path>"` in `ravdo.toml`. The path is relative to
   the project root (absolute paths work too). It replaces the built-in for this project only, and
   only the override runs. A missing file is an error (exit 127); ravdo does not fall back.
2. **Built-in**: the Python command that ships with ravdo (`doctor`, `check`, `records`, ...).
3. **Project plugin**: `ravdo-<cmd>` in `.ravdo-plugins/` at the project root. Set
   `[plugins] dir = "<path>"` to use another directory. Project plugins live outside `.ravdo/`
   so `ravdo upgrade` never touches them.
4. **Bundled plugin**: `ravdo-<cmd>` in `.ravdo/plugins/` (part of the framework; replaced on
   upgrade).
5. **PATH**: `ravdo-<cmd>` anywhere on `PATH`.

Nothing found: `unknown command` with the places searched, exit 2. A plugin named after a
built-in never runs; `ravdo doctor` flags it (use an override instead). Command names with path
parts (`/`, a leading `.`) are never looked up. `--help`, `help` and no arguments always print
the built-in usage. Plugins and overrides need a project (`ravdo.toml`); `version` and `init` work
without one.

`ravdo doctor` prints the protocol, every plugin found in the project and bundled directories,
and every override (a missing or non-executable override counts as a problem).

## The protocol (v1)

The default config records `protocol = 1` under `[ravdo]`. v1 is deliberately small:

- **Arguments**: everything after `<cmd>`, unchanged.
- **Environment**: the caller's, plus
  - `RAVDO_ROOT`: absolute path of the project root.
  - `RAVDO_PROTOCOL`: the protocol version ravdo speaks (`1`).
  - `RAVDO_CONFIG`: path to the resolved config as JSON (the same text as `ravdo config --json`).
    It is a temp file that ravdo deletes when the call ends; copy it if you need it later.
- **Working directory**: the caller's (like `git`), so relative path arguments work. Use
  `RAVDO_ROOT` for project paths.
- **Result**: stdout, stderr and the exit code pass straight through; the plugin's exit code is
  ravdo's exit code (a signal death becomes 128+N). Commands with structured output accept
  `--json`.
- **Errors from ravdo itself**: 126 when the file is not executable or cannot start (no shebang,
  missing interpreter), 127 when an override points at a missing file.

`ravdo config --json` is the only `ravdo.toml` parser a plugin needs: the defaults merged with the
project's file, keys sorted, TOML dates as ISO text, no timestamps, so the output is the same on
every run. Read `RAVDO_CONFIG` inside a plugin; call `ravdo config --json` from anything else.

A change to the protocol needs a new number, a migration and a CHANGELOG entry (ADR-0002).

## Writing one

```sh
#!/bin/sh
# .ravdo-plugins/ravdo-hello
echo "hello from $RAVDO_ROOT (protocol $RAVDO_PROTOCOL): $*"
```

```python
#!/usr/bin/env python3
# .ravdo-plugins/ravdo-name
import json, os
with open(os.environ["RAVDO_CONFIG"], encoding="utf-8") as fh:
    print(json.load(fh)["project"]["name"])
```

`chmod +x` the file. To replace a built-in, point an override at it:

```toml
[commands.override]
scan = "tools/scan"
```

## Trust

A plugin or override is code the project already chose to run, the same as `[commands]`. ravdo
runs executables only from the project, `.ravdo/` and `PATH`.

## Windows

Untested. ravdo starts the file directly, so it needs something Windows can execute (an `.exe`,
or a script with a registered file association); shebang lines are not honored there. In the
plugin directories the name must be exactly `ravdo-<cmd>` (no extension); on `PATH` the usual
`PATHEXT` extensions apply.
