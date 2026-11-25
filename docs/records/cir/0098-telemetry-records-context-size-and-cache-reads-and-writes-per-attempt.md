---
id: doc-cir-98
title: 'CIR-0098: Telemetry records context size and cache reads and writes per attempt'
type: other
created_date: '2026-11-25'
---

# CIR-0098: Telemetry records context size and cache reads and writes per attempt

Status: done 2026-11-25 · Tasks: RV-44 · Decisions: none · Commits: 35f0bb4, 68370e4

**Scope / outcome.** Attempts carry `context{peak, avg, requests, cache_read, cache_write}` when the log has per-request usage (Claude message usage, collapsed per message id; Codex `last_token_usage`, once per change of the running total). `cache_write` is null when the source logs none. `telemetry report` rows add `avg_context`, `avg_peak_context`, `avg_cache_read` and `avg_cache_write`, blank when no attempt records them; period rows add `context_delta`; `--by` takes a list (`--by size,period`).

**Changes** (significant only). telemetry/sources.py, harvest.py, report.py, telemetry/__init__.py, telemetry-store.md, tests/test_telemetry_context.py (8 tests).

**Verification** RED: 7 errors and 1 failure. GREEN on all 9 telemetry suites under `--full`. Worker `check --jobs 4`: All checks passed (328s). `worker finish`: `check --full` passed. Worker harvested its own live Claude session: avg context 78,537, peak 173,560 tokens. Not verified: real Codex data, multi-period deltas, the table width on a narrow terminal.

**Deviations.** Cache counts sit inside `context`; `tokens` and pricing are unchanged. `--by size,period` prints two tables, not a cross-tab. Cache read and write averages are session totals per attempt, not per request.

**Discoveries and limits.** Codex logs now carry `cache_write_input_tokens`, recorded but not priced (RV-166). Records harvested before this change stay blank until re-harvested.

**Follow-ups** (task ids). RV-166 (filed with `ravdo followups` from the handoff).

## Implementation notes (worker)

Worker: claude opus effort medium (batch 2026-11-25, wave 5).

## Integration notes (coordinator)

CDR candidates: none (CDR-0001 covers additive fields). Corrections: 0. Reachable: yes, `telemetry harvest` then `telemetry report [--by size,period] [--json]`.
