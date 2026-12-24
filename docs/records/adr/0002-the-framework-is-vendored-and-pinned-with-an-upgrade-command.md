---
id: decision-adr-2
title: 'ADR-0002: The framework is vendored and pinned, with an upgrade command'
date: '2026-10-29'
status: superseded
---

# ADR-0002: The framework is vendored and pinned, with an upgrade command

Status: superseded

**Context.** Projects need framework updates by version, offline and inside worktrees and CI, without a runtime dependency on a package registry.

**Decision.** `.ravdo/` is committed to each project with `.ravdo/lock.json` (version, source, source commit, file hashes). `ravdo upgrade` fetches a tagged release (or a local path), replaces `.ravdo/`, re-renders the managed blocks, runs migrations newer than the old version in order, rewrites the lock and commits. Versions are semver; a change to the shape of `ravdo.toml` or the board needs a migration and a CHANGELOG entry.

**Alternatives.** Pip/npm package (needs a registry, harder to pin per worktree); submodule; Copier-style template (merges project files).

**Consequences.** Every consuming repo carries a copy of the framework in git history. Upgrades are ordinary commits and reversible.

**Links.** ADR-0001

**Update 2026-12-24.** Superseded by ADR-0011, which the human accepted on 2026-12-24. The committed framework it describes stays supported.
