---
id: doc-cir-242
title: 'CIR-0242: RV-84: harvest gathers worktree timings, and the store directory can be redirected'
type: other
created_date: '2026-12-22'
---

# CIR-0242: RV-84: harvest gathers worktree timings, and the store directory can be redirected

Status: done 2026-12-22 · Tasks: RV-84 · Decisions: ADR-0007 · Commits: 3c8ae0a, 5bb6a8d

**Scope / outcome.** Harvest gathers worktree command timings into the selected store; an environment variable redirects the bundled store.

**Changes** (significant only). Timing import before session attribution; `RAVDO_TELEMETRY_DIR`; conformance isolation.

**Verification** RED 9 of 10, then green. Full suite: 72 modules OK. Fast check: all passed. Not verified: live harvest of a real worker.

**Deviations.** Override covers bundled JSONL only; only task-branch worktrees are read.

**Discoveries and limits.** See Known limitations in `telemetry-store.md`.

**Follow-ups** None.

## Implementation notes (worker)
The override is applied where the selected store is built, not in `Store`, so harvest can still read each checkout's own directory.

## Integration notes (coordinator)

Merged by `worker finish` (ff53300): `check --full` `All checks passed. (432s)`, pushed, hosted CI
passed. Worker claude sonnet medium, first pass. The live harvest the worker could not verify ran at
this close-out: 13 timing records imported, and the attempt shows `check_s` 1064, `model_s` 161 and
`tools_s` 17. No CDR candidates, no follow-ups. This push also carried RV-336, so its `check --full`
gate is this run.
