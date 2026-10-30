---
id: decision-adr-5
title: 'ADR-0005: Commands are executables behind a versioned protocol'
date: '2026-10-29'
status: accepted
---

# ADR-0005: Commands are executables behind a versioned protocol

Status: accepted

**Context.** ravdo starts as Python, but the owner wants to rewrite parts in another language (Go) over time and to write individual commands in whatever fits (Rust, Ruby). Today every command is a function in `cli.py`, and config is parsed by Python only.

**Decision.** A command is an executable behind a small versioned protocol (the `git foo` -> `git-foo` model). `ravdo <cmd>` resolves, in order: a project override (`[commands.override] <cmd> = "<path>"` in `ravdo.toml`), the built-in Python command, then `ravdo-<cmd>` looked up in the project plugin directory (`.ravdo-plugins/` by default; `[plugins] dir` in `ravdo.toml` sets another path), then in the framework's bundled `.ravdo/plugins/`, then on `PATH`. Project plugins live outside `.ravdo/` because `ravdo upgrade` replaces that folder (ADR-0002). The executable receives its arguments plus `RAVDO_ROOT`, `RAVDO_PROTOCOL` and `RAVDO_CONFIG` (path to the resolved config as JSON in a temp file that ravdo deletes after the call); stdout and the exit code are the result, and structured commands accept `--json`. `ravdo config --json` is the only place `ravdo.toml` is parsed, so plugins never re-implement it. The built-in commands are routed through the same dispatch table, so any one of them can be replaced by a binary without touching the rest (gradual rewrite). `ravdo.toml` records `protocol = 1`; a change to the protocol needs a migration and a CHANGELOG entry (ADR-0002). v1 stays small: arguments, env, stdout, exit code, JSON for structured output.

Trust model: a project override or plugin is code the project already chose to run, the same as `[commands]` in `ravdo.toml` today. ravdo loads executables only from the project, `.ravdo/` and `PATH`, never from anywhere else.

**Alternatives.** A Python plugin API (ties plugins to Python); embedding another runtime (heavy); a long-lived JSON-RPC server (more moving parts than a CLI needs); no extension point (a rewrite becomes all-or-nothing).

**Consequences.** Any language can implement a command with no SDK. A process starts per call (fine for a CLI). Shebang resolution on Windows needs care, and Windows stays untested until a task says otherwise. A public protocol must be kept stable, so v1 is deliberately minimal. The Python core stays standard-library only (ADR-0003). Project plugins are project-owned (ADR-0001), so upgrades never touch them; only the bundled `.ravdo/plugins/` is replaced.

**Links.** ADR-0001, ADR-0002, ADR-0003, ADR-0006
