---
id: RV-74
title: '[CORE-040] Telemetry report: cost per slice from tokens and prices'
status: Done
assignee:
  - '@rv75'
created_date: '2026-10-31 04:18'
updated_date: '2026-11-12 02:47'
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
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Integrated with RV-75/74/76 on one branch. CIR-0059; CDR-0003 proposed (RV-76).
<!-- SECTION:FINAL_SUMMARY:END -->
