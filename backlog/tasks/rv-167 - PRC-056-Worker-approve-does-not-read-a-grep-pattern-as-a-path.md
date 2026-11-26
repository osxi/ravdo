---
id: RV-167
title: '[PRC-056] Worker approve does not read a grep pattern as a path'
status: Done
assignee:
  - '@rv168'
created_date: '2026-11-26 00:39'
updated_date: '2026-11-26 03:50'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 164000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-116 (CIR, live trial): worker approve denied 'grep -nE "/home/|@" file' because outside() read the quoted pattern as a path outside the worktree.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `grep -E "/home/|@" notes.txt` is not denied as outside the worktree while a grep file argument outside it still is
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
Approved 2026-11-25 (batch of 12, wave 1): claude sonnet medium, after RV-168 on the same worker.

2026-11-25 coordinator: claimed for rv168 (claude sonnet medium) on feat/rv-168-approval-choices, after RV-168.

2026-11-25 coordinator: merged on feat/rv-168-approval-choices (CHANGELOG conflict with RV-120 resolved by keeping both); check --full green. claude sonnet medium. Reachable: worker approve and worker watch with the bundled Herdr launcher.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0106. Follow-ups RV-174, RV-177.
<!-- SECTION:FINAL_SUMMARY:END -->
