---
id: doc-cir-48
title: 'CIR-0048: RV-122 Launch from the main workspace'
type: other
created_date: '2026-11-08'
---

# CIR-0048: RV-122 Launch from the main workspace

Status: done 2026-11-08 · Tasks: RV-122 · Decisions: none · Commits: merge of feat/rv-122-main-workspace (board conflict resolved by hand)

**Scope / outcome.** Without `HERDR_WS`, `worker launch` from a focused worker workspace (Herdr 0.9.5) now launches from the main checkout's workspace, read from `worktree list --workspace <focused>` `source.source_workspace_id`. An explicit `HERDR_WS` is never retargeted; anything unknown keeps the focused workspace so Herdr's own error shows.

**Changes** (significant only). framework/lib/ravdo/launcher_herdr.py (`main_workspace()`); tests/test_worker.py (fake Herdr 0.9.5 linked focus, two tests); delegation.md (HERDR_WS default and the `source_workspace_id` field; a duplicated field line removed).

**Verification** RED (`linked_worktree_source`) then GREEN; worker test --full green (50s); check --full green (44s) after merge. Live: real Herdr 0.9.5 reports `source_workspace_id: w5` for worker workspace rv-122 while focus sat on a worker. Not verified: a real launch without `HERDR_WS` (Wave 1 launched with `HERDR_WS=w5`).

**Deviations.** None beyond the safe fallbacks above.

**Discoveries and limits.** A closed main checkout still surfaces Herdr's raw `linked_worktree_source` error.

**Follow-ups** (task ids). None filed; the next wave launches without `HERDR_WS` as the live check.

## Implementation notes (worker)

Worker: claude sonnet high; accepted first pass.

## Integration notes (coordinator)

Doc note from the handoff added to delegation.md at integration (RV-124 owned that file during the wave).
