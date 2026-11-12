---
id: RV-125
title: '[PRC-033] Claim notes on main stop conflicting with worker task notes'
status: Done
assignee:
  - '@rv125'
created_date: '2026-11-09 01:52'
updated_date: '2026-11-12 02:41'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 122000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Wave 1 (2026-11-08): the coordinator's claim note (provider, model, effort, as delegation.md asks) on main and each worker's own note on its branch both edit the task file's notes and updated_date, so RV-121 and RV-122 stopped worker finish on a merge conflict and needed a hand resolution. Pick one owner for task-file edits during a running slice (e.g. workers leave notes in the handoff only, or the claim records provider and model somewhere else).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 worker finish on a slice whose worker added a task note no longer conflicts with the claim note (test with a scratch repo)
- [x] #2 delegation.md and the worker contract say who writes task notes during a slice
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
Coordinator owns the task file during a slice; worker finish keeps main's task file on a task-file-only conflict. CIR-0056.
<!-- SECTION:FINAL_SUMMARY:END -->
