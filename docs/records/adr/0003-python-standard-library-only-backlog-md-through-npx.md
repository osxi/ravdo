---
id: decision-adr-3
title: 'ADR-0003: Python standard library only; Backlog.md through npx'
date: '2026-10-29'
status: accepted
---

# ADR-0003: Python standard library only; Backlog.md through npx

Status: accepted

**Context.** The tooling must run anywhere an agent runs, with nothing to install first, and the board is Backlog.md (a Node CLI).

**Decision.** The framework is Python 3.11+ with the standard library only (tomllib for config). The Backlog.md CLI runs through `npx` at a version pinned in `ravdo.toml`; ravdo reads task files directly for its own board checks, so only task creation and editing need Node. Dev-only tools for ravdo's own code (e.g. ruff) are not required by consuming projects.

**Alternatives.** A compiled binary (build and distribution burden); Node for everything (second runtime for most stacks).

**Consequences.** No dependency resolution for users; Python 3.11 is the floor; pure-Python process handling must work on Linux and macOS (Windows is untested until a task says otherwise).

**Links.** ADR-0001. Partly superseded by ADR-0006 (Backlog.md through npx); the Python standard-library rule stands.
