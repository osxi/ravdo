---
id: doc-cir-2
title: 'CIR-0002: Delegation docs parity, check jobs and format, human gates'
type: other
created_date: '2026-10-30'
---

# CIR-0002: Delegation docs parity, check jobs and format, human gates

Status: done 2026-10-30 · Tasks: RV-31, RV-32, RV-9 · Decisions: none · Commits: af9d11d, 207c226, a6db3d6

**Scope / outcome.** Three parallel workers (provider claude, standard tier, medium effort; RV-28 deferred to avoid a second worker on the cli.py hotspot). Delegation and worker-contract docs reach parity; `check --jobs N`, `test --jobs N` (as RAVDO_JOBS) and a configured `format`; gates.md.

**Changes** (significant only). check.py owns argument parsing and a concurrency cap; contract and delegation docs carry the standing rules, correction round, Codex, monitor and context sections; gates.md plus a board test pinning the debt output.

**Verification** `.ravdo/ravdo check --full` after each merge: All checks passed. Not verified: how gates.md reads to a human; RAVDO_JOBS is not consumed by ravdo's own test command.

**Deviations.** Format step is compileall until ruff (RV-23). Codex retry cap stays prose (no config key).

**Discoveries and limits.** Launched without arming a watcher, so finished workers went unnoticed until the human asked; RV-8 covers the watcher.

**Follow-ups** (task ids). Codex retry cap key; fork-gate hint in `ready`.

## Implementation notes (worker)

## Integration notes (coordinator)
