---
id: RV-137
title: >-
  [PRC-036] worker finish keeps main for every task file a multi-task branch
  touched
status: Done
assignee:
  - '@coordinator'
created_date: '2026-11-12 02:47'
updated_date: '2026-11-12 02:53'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies:
  - RV-125
priority: medium
type: bug
ordinal: 134000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-75: one branch for RV-75/74/76 conflicted on all three task files; RV-125 resolves only the branch's own task (backlog/tasks/rv-75 - *). Extend it to every conflicted backlog/tasks/ file when nothing else conflicts, or to the tasks claimed by the same agent.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 worker finish on a branch whose only conflicts are several task files resolves them in main's favor and names each one
- [x] #2 A conflict in a non-task file still stops finish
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
finish resolves every conflicted task file in main's favour. CIR-0060.
<!-- SECTION:FINAL_SUMMARY:END -->
