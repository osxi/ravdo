---
id: RV-61
title: '[CORE-028] Pluggable telemetry store'
status: To Do
assignee: []
created_date: '2026-10-31 02:43'
updated_date: '2026-10-31 02:44'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-59
ordinal: 61000
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 telemetry-store gap: replace direct Store construction in timing, harvest, outcomes and reporting with one selected adapter per ADR-0007 after acceptance. Retain bundled JSONL, latest-id-wins, idempotency, synthetic counts only and best-effort timing.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 JSONL and a synthetic BYO store pass load/append conformance; all telemetry callers use the selector, timing-store failure cannot fail a command, and doctor reports the selected store.
<!-- AC:END -->
