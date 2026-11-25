---
id: doc-cir-79
title: 'CIR-0079: Telemetry splits attempt time into model, check/test, tools and idle'
type: other
created_date: '2026-11-24'
---

# CIR-0079: Telemetry splits attempt time into model, check/test, tools and idle

Status: done 2026-11-24 · Tasks: RV-30 · Decisions: CDR-0001 · Commits: a50e3fe

**Scope / outcome.** Harvest pairs Claude and Codex tool calls by id, bounds turns by prompts and model/tool events, and takes check/test intervals from the task's timing records. Each attempt now has `wall_s` (first to last timestamp), `duration_s` as active time, `time{model_s,check_s,tools_s,idle_s}` and, for Claude, `active_s` from the logged API duration. Overlapping calls count once, a call with no result ends at the next event, and resume gaps and idle tails count as idle.

**Changes** (significant only). framework/lib/ravdo/telemetry/timesplit.py (new), sources.py (in-memory timeline; call ids never stored), harvest.py, telemetry-store.md, tests/test_telemetry_time.py.

**Verification** Synthetic fixtures, tests written first. `worker finish`: `check --full` passed. On a real transcript after the merge: RV-30's attempt read wall 1283s, model 498s against a logged API time of 514s, tools 785s, idle 0, check 0.

**Deviations.** `duration_s` changed from wall time to active time, and `wall_s` keeps the old value. All of the task's timing names count as check/test. A timing that doesn't overlap one of the session's calls counts 0. Codex has no `active_s`.

**Discoveries and limits.** AC #2 holds only for attempts whose worktree still exists. `owns()` accepts live worktrees only, so `harvest --all` recomputed 3 sessions, and RV-155, RV-130 and older records keep wall-time `duration_s` with no split (RV-157). `check_s` stays 0 for workers until RV-84. Report doesn't show the split yet (RV-158).

**Follow-ups** (task ids). RV-157, RV-158, RV-84 (existing).

## Implementation notes (worker)

Worker: claude opus effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidate (duration_s means active time): dismissed. The task's AC #1 requires it, and CDR-0001 doesn't define duration_s. Corrections: 0. Reachable: yes, through `telemetry harvest` and `worker finish|close`. review-debt: the human should judge whether AC #2's live-worktree limit is acceptable for Done or whether RV-157 should block it.
