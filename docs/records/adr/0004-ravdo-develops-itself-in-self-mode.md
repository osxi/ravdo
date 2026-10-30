---
id: decision-adr-4
title: 'ADR-0004: ravdo develops itself in self mode'
date: '2026-10-29'
status: accepted
---

# ADR-0004: ravdo develops itself in self mode

Status: accepted

**Context.** A process framework that its own authors do not use is untested. ravdo should be built with ravdo.

**Decision.** The ravdo repo is a ravdo project (`ravdo.toml` with `[ravdo] mode = "self"`, prefix RV). `.ravdo` is a relative symlink to `framework/`, so every command and every worktree runs its own checkout's framework. `lock.json` is not written and `upgrade` reports 'self-hosted'. The fallback gate if a change breaks the CLI is `python3 -m unittest discover -s tests`. Releases are board tasks that bump `framework/VERSION`, add a CHANGELOG entry (and a migration if needed), and tag.

**Alternatives.** Develop ravdo as a plain repo and dogfood only through a separate test project.

**Consequences.** A broken CLI can block the board; the unit-test fallback and git history are the safety net. Changes reach consuming projects only through tags.

**Links.** ADR-0001, ADR-0002
