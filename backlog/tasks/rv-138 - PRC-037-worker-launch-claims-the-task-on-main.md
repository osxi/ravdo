---
id: RV-138
title: '[PRC-037] worker launch claims the task on main'
status: Done
assignee:
  - '@rv138'
created_date: '2026-11-12 02:56'
updated_date: '2026-11-22 00:26'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies:
  - RV-51
priority: low
type: feature
ordinal: 135000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the RV-51 automation audit (F1): launch prints the claim command and the coordinator runs it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 After launch the task shows In Progress with the assignee and a provider/model/effort record, with no manual step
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
Wave 4 2026-11-12: claude sonnet medium (worker rv138).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0065. launch claims the task on main in one task-file commit, falling back to the manual line. One review round (stdin closed, path from board get). Reachable: yes, worker launch. Live Herdr launch confirmed at the next launch.
<!-- SECTION:FINAL_SUMMARY:END -->
