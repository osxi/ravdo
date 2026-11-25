---
id: RV-145
title: '[PRC-044] worker finish keeps the handoff after removing the worktree'
status: Done
assignee:
  - '@rv145'
created_date: '2026-11-13 01:26'
updated_date: '2026-11-25 02:47'
labels:
  - P1
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 142000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found integrating RV-123 (2026-11-12): the handoff lives in the worktree's ignored reports/, so finish's worktree removal deleted it before the coordinator copied the CIR draft and follow-ups.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 After worker finish the handoff is readable from the main checkout's reports/ and finish prints its path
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
Launched rv145: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0068. finish and close copy the handoff to the main checkout's reports/ and print its path. Reachable: yes, on every finish or close.
<!-- SECTION:FINAL_SUMMARY:END -->
