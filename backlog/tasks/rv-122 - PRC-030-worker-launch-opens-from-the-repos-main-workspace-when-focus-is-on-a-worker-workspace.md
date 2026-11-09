---
id: RV-122
title: >-
  [PRC-030] worker launch opens from the repo's main workspace when focus is on
  a worker workspace
status: Done
assignee:
  - '@rv122'
created_date: '2026-11-08 18:22'
updated_date: '2026-11-09 03:59'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 119000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Herdr 0.9.5 moves focus to each new worker workspace, so the next launch without HERDR_WS fails with linked_worktree_source (seen 2026-11-08). Launch should pick the workspace open on the main checkout (worktree list source_workspace_id) when the focused one is a linked worktree.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A second launch without HERDR_WS succeeds while focus is on a worker workspace (fake Herdr 0.9.5 test)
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
Wave 1 (2026-11-08): claude sonnet high, launched from HERDR_WS=w5.

Worker: launch picks worktree list source_workspace_id when focus is on a worker workspace; see reports/rv-122-handoff.md
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Launch without HERDR_WS from a focused worker workspace uses the main checkout's workspace (source_workspace_id); field confirmed on real Herdr 0.9.5. CIR-0048.
<!-- SECTION:FINAL_SUMMARY:END -->
