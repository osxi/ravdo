---
id: decision-adr-1
title: 'ADR-0001: Two layers: framework-managed and project-owned'
date: '2026-10-29'
status: accepted
---

# ADR-0001: Two layers: framework-managed and project-owned

Status: accepted

**Context.** A boilerplate that is copied once goes stale; one that rewrites project files on update is unsafe. The process needs both shared files (CLI, playbooks) and project files (vision, board, records).

**Decision.** Everything ravdo owns lives in `.ravdo/` (replaced whole on upgrade) or in a marked block inside a project-owned file (`AGENTS.md`, `CLAUDE.md`, `.gitignore`; replaced block-only). Everything else is the project's: `ravdo.toml`, `docs/**`, `backlog/**`, the code. Upgrades never write outside the two managed areas; schema changes to project files go through migrations.

**Alternatives.** Copy-once scaffold (no updates); template merge tools (merge conflicts in project files); git submodule (awkward with worktrees).

**Consequences.** Local edits inside `.ravdo/` are detected by hash and block an upgrade until moved into `ravdo.toml` or project docs. Customization needs explicit extension points in `ravdo.toml`.

**Links.** ADR-0002, ADR-0004
