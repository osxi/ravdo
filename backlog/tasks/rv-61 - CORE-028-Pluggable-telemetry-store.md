---
id: RV-61
title: '[CORE-028] Pluggable telemetry store'
status: Done
assignee:
  - '@codex'
created_date: '2026-10-31 02:43'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-59
priority: high
type: feature
ordinal: 61000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 telemetry-store gap: replace direct Store construction in timing, harvest, outcomes and reporting with one selected adapter per ADR-0007 after acceptance. Retain bundled JSONL, latest-id-wins, idempotency, synthetic counts only and best-effort timing.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 JSONL and a synthetic BYO store pass load/append conformance; all telemetry callers use the selector, timing-store failure cannot fail a command, and doctor reports the selected store.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: codex gpt-6.1-sol effort high (wave 3, 2026-11-02)

Implemented one telemetry store selector for harvest, outcomes, reporting and command/check timings; JSONL and independent synthetic snapshot store pass the same conformance suite. Doctor resolves the selected executable without invoking it. Captured RED before implementation; full telemetry, adapter, check and doctor suites passed; corrected the doctor dispatch fixture and reran its full suite successfully. worker.py is unchanged. Final fast check and handoff follow.
<!-- SECTION:NOTES:END -->
