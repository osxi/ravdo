---
id: RV-34
title: '[CORE-012] ready hints at a fork gate'
status: Done
assignee:
  - '@rv34'
created_date: '2026-10-30 21:50'
updated_date: '2026-11-09 03:58'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 34000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Only the debt gate is computed. Hint when needs-decision tasks are open.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ready prints a line naming open needs-decision tasks as a possible fork gate, covered by a test
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Added one possible fork gate hint naming open needs-decision task IDs in numeric order. Tests cover open To Do/In Progress decisions across lane filters, exclusion of Done/archived decisions, and absence without open decisions. Captured RED, then board suite GREEN (17 tests); observed the hint through ready. Task remains In Progress for coordinator review.
<!-- SECTION:NOTES:END -->
