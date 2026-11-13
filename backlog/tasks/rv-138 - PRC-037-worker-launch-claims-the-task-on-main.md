---
id: RV-138
title: '[PRC-037] worker launch claims the task on main'
status: In Progress
assignee:
  - '@rv138'
created_date: '2026-11-12 02:56'
updated_date: '2026-11-13 01:18'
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
- [ ] #1 After launch the task shows In Progress with the assignee and a provider/model/effort record, with no manual step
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
Wave 4 2026-11-12: claude sonnet medium (worker rv138).
<!-- SECTION:NOTES:END -->
