---
id: RV-15
title: '[CORE-007] `telemetry suggest` and the approval-table prefill'
status: Done
assignee:
  - '@rv15'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:57'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-5
dependencies:
  - RV-12
  - RV-14
  - RV-11
priority: high
type: feature
ordinal: 15000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`ravdo telemetry suggest --size M --category CORE [--lane x] [--scope project|user]` ranks provider/model/effort from history, and the wave playbook pre-fills the approval table from it.

## Why (user value)
Model and effort picks improve with evidence, while a human still approves every wave.

## Scope
Rank by first-pass acceptance, corrections, check-full pass rate, API-equivalent cost and wall time, with sample counts; back off from size+category to size to everything when samples are thin; never suggest a model outside [models] allowed; mark ask-first picks. Output is one evidence column per row ('user: 9 slices, 89% first pass, about $1.40') or 'no history: guideline pick'.

## Out of scope
Auto-picking without approval.

## Verification
Synthetic histories: ranking, back-off, allowed-list filtering, ask-first marking.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 suggest ranks candidates with sample counts and backs off when data is thin
- [x] #2 It never returns a model outside [models] allowed and marks ask-first picks
- [x] #3 wave.md tells the coordinator to pre-fill the approval table from suggest, and approval is unchanged
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Waits on CDR-0001 (user store record shape, proposed 2026-11-08) before launch.

CDR-0001 accepted 2026-11-08. Worker: codex gpt-6.1-sol effort medium (wave 2026-11-08)

Implemented evidence-ranked suggest and wave approval prefill. Synthetic RED captured; four full telemetry suites passed. Ranking, cohort and fallback choices are documented in wave.md and reports/rv-15-handoff.md. Coordinator retains Done transition.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0043 (docs/records/cir/0043-rv-15-telemetry-suggest-and-the-approval-table.md)
<!-- SECTION:FINAL_SUMMARY:END -->
