---
id: RV-74
title: '[CORE-040] Telemetry report: cost per slice from tokens and prices'
status: In Progress
assignee:
  - '@codex'
created_date: '2026-10-31 04:18'
updated_date: '2026-11-12 02:36'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: medium
type: feature
ordinal: 72000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-13: nothing reads telemetry_prices.json yet.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 report shows cost per slice from tokens and telemetry_prices.json, and 'unknown' for a model without a price
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Cost aggregation and unknown propagation already existed in report.py. Added CLI regression coverage reading a synthetic price file across all six slice dimensions, table/JSON output, dated model ids and mixed priced/unpriced groups. No RED captured because acceptance behavior already passed. Full telemetry suites and fast check recorded in handoff.
<!-- SECTION:NOTES:END -->
