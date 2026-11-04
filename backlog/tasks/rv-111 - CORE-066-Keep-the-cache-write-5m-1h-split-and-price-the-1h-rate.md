---
id: RV-111
title: '[CORE-066] Keep the cache-write 5m/1h split and price the 1h rate'
status: In Progress
assignee:
  - '@codex'
created_date: '2026-11-03 02:19'
updated_date: '2026-11-04 22:28'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: medium
ordinal: 109000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up of RV-110: cost currently prices all cache writes at the 5-minute rate, understating cost.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Harvest keeps the 5m/1h cache-write split
- [x] #2 cost_usd uses cache_write_long for 1h writes
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Preserved disjoint short and long cache-write counts for worker and advisor usage; report prices long writes with cache_write_long. Legacy aggregate-only counts retain the short-rate fallback. RED captured before implementation; full telemetry, pricing, and store suites pass. Worker handoff and CIR draft: reports/rv-111-handoff.md. Coordinator retains Done and final handoff/CIR review.

Full repository check passed: All checks passed. (44s). Privacy scan clean. No follow-ups required. Final fast check and commit recorded in the worker handoff; coordinator review/CIR linking remains pending.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Worker slice: harvest preserves the 5m/1h split for worker and advisor cache writes; report uses cache_write_long for 1h cost. Both acceptance criteria verified. Handoff and CIR draft: [reports/rv-111-handoff.md](reports/rv-111-handoff.md). Coordinator must review the handoff, commit/link the CIR, and mark Done.
<!-- SECTION:FINAL_SUMMARY:END -->
