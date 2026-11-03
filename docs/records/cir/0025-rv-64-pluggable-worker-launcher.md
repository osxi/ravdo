---
id: doc-cir-25
title: 'CIR-0025: RV-64 pluggable worker launcher'
type: other
created_date: '2026-11-02'
---

# CIR-0025: RV-64 pluggable worker launcher

Status: done 2026-11-02 · Tasks: RV-64 · Decisions: ADR-0007 · Commits: merge of feat/rv-64-launcher-adapter

**Scope / outcome.** Worker launch effects (worktree, permissions, agent start, contract delivery) sit behind a selectable launcher (`[worker] launcher`, default herdr); synthetic plain-git/tmux launchers pass the same conformance; doctor reports it.

**Changes** (significant only). launcher.py, launcher_herdr.py, launcher_conformance.py, ravdo-launcher-herdr plugin, worker.py delegates effects, docs worker-launchers.md.

**Verification** check --full green (53s) after merge. Not verified: real Herdr/tmux/provider session, Windows. Worker: codex gpt-6.1-sol high.

**Deviations.** Optional launcher key defaults to herdr (no migration); public entry is `worker conformance`. Merge conflicts in cli.py, doctor.py, test_dispatch.py resolved by the coordinator (RV-61 overlap).

**Discoveries and limits.** Watch suggestion remains Herdr-specific until RV-65.

**Follow-ups** (task ids). RV-65.

## Implementation notes (worker)

## Integration notes (coordinator)
