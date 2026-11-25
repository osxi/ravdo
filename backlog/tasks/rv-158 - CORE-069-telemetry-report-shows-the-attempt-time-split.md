---
id: RV-158
title: '[CORE-069] telemetry report shows the attempt time split'
status: Done
assignee:
  - '@rv158'
created_date: '2026-11-25 04:25'
updated_date: '2026-11-25 14:26'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: low
type: feature
ordinal: 155000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-30 (CIR-0079): attempt records carry time{model_s,check_s,tools_s,idle_s} but report shows none of it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 report --json rows carry avg_idle_minutes and the other split averages for harvested attempts
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-25 (batch of 15, wave 2): claude sonnet medium.

Launched rv158: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0090 (docs/records/cir/0090-telemetry-report-shows-the-attempt-time-split.md).
<!-- SECTION:FINAL_SUMMARY:END -->
