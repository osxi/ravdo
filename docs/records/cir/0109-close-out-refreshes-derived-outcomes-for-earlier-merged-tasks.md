---
id: doc-cir-109
title: 'CIR-0109: Close-out refreshes derived outcomes for earlier merged tasks'
type: other
created_date: '2026-11-25'
---

# CIR-0109: Close-out refreshes derived outcomes for earlier merged tasks

Status: done 2026-11-25 · Tasks: RV-160 · Decisions: none · Commits: 589320e

**Scope / outcome.** Every telemetry harvest derives git outcomes for all stored tasks, so the harvest run by `worker finish` and `close` updates an older task's `post_merge_fixes` and `regression`.

**Changes** (significant only). framework/lib/ravdo/telemetry/harvest.py, derive.py, telemetry-store.md, tests/test_telemetry_outcomes.py, tests/test_worker_finish.py.

**Verification** Tests first (4 failing), then the five telemetry and worker-finish suites with `--full`: OK. `check --jobs 4`: All checks passed (317s). Not verified: a real close-out and the real store.

**Deviations.** Stored tasks include outcome-only ones; manual `harvest <ID>` refreshes older tasks too.

**Discoveries and limits.** An unchanged pass over 118 merged tasks took 7.1s on this repo.

**Follow-ups** (task ids). RV-178.

Worker: claude sonnet effort medium.

## Implementation notes (worker)

## Integration notes (coordinator)
