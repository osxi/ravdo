---
id: RV-141
title: '[PRC-040] worker finish commits the board and records close-out'
status: In Progress
assignee:
  - '@rv141'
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
ordinal: 138000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the RV-51 automation audit (F4): after finish the coordinator commits board and records changes by hand.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The tree is clean after finish and close-out, with the board and records changes committed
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
Wave 4 2026-11-12: claude sonnet high (worker rv141).
<!-- SECTION:NOTES:END -->
