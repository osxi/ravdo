---
id: RV-113
title: '[PRC-025] Verify worker finish against live Herdr'
status: Done
assignee: []
created_date: '2026-11-04 22:20'
updated_date: '2026-11-12 02:41'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: chore
ordinal: 111000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-33 assumed Herdr shapes for agent exit, workspace list (worktree.path match) and workspace close --group from a fake. Acceptance: one real worker finish on a scratch task closes its agent, worktree and workspace.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A real run on a scratch task closes agent, worktree and workspace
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
Live Herdr worker finish (RV-125) closed agent, worktree and workspace. CIR-0057.
<!-- SECTION:FINAL_SUMMARY:END -->
