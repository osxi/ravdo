---
id: doc-cir-90
title: 'CIR-0090: Telemetry report shows the attempt time split'
type: other
created_date: '2026-11-25'
---

# CIR-0090: Telemetry report shows the attempt time split

Status: done 2026-11-25 · Tasks: RV-158 · Decisions: none · Commits: 3f9ab8f, 332630f, 832e5a2

**Scope / outcome.** `telemetry report` rows (table and `--json`) carry `avg_model_minutes`, `avg_check_minutes`, `avg_tools_minutes` and `avg_idle_minutes`, averaged over attempts that have a `time` record; a slice with none shows blank (`null`), not zero.

**Changes** (significant only). framework/lib/ravdo/telemetry/report.py (`split_averages`), framework/docs/process/telemetry-store.md, tests/test_telemetry_time.py.

**Verification** RED: KeyError on `avg_model_minutes`; GREEN on test_telemetry_time and test_telemetry (35 tests). Worker `check --jobs 4`: All checks passed (408s). `worker finish`: `check --full` passed. Coordinator ran `telemetry report` on the real store: claude 3.8 model / 0.0 check / 9.6 tools / 10.6 idle minutes per timed attempt, codex blank.

**Deviations.** The worker's doc sentence moved the cost note onto the time columns; the coordinator fixed it (832e5a2) and added that the parts need not sum to `avg_minutes`, which averages every attempt.

**Discoveries and limits.** Check time is 0 on real data because command-run timings stay in the worktrees (RV-84). The table is now wide; not judged on a narrow terminal.

**Follow-ups** (task ids). None new (RV-84 covers check time).

## Implementation notes (worker)

Worker: claude sonnet effort medium (batch 2026-11-25, wave 2).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 1 (coordinator doc fix). Reachable: yes, `telemetry report [--json]`.
