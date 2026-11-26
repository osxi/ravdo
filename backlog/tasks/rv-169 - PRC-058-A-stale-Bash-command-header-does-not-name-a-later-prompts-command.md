---
id: RV-169
title: '[PRC-058] A stale Bash command header does not name a later prompt''s command'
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
ordinal: 166000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-116: risk read from code, not reproduced; old Bash command text above a live non-Bash prompt could name the wrong command.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a pane with old `Bash command` text above a live non-Bash prompt parses with no command (risk seen by reading code, not reproduced)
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
Approved 2026-11-25 (batch of 12, wave 1): claude sonnet medium, after RV-167 on the same worker.

2026-11-25 coordinator: claimed for rv168 (claude sonnet medium) on feat/rv-168-approval-choices, after RV-168.

2026-11-25 coordinator: merged on feat/rv-168-approval-choices (CHANGELOG conflict with RV-120 resolved by keeping both); check --full green. claude sonnet medium. Reachable: worker approve and worker watch with the bundled Herdr launcher.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0107. Follow-ups RV-175, RV-176.
<!-- SECTION:FINAL_SUMMARY:END -->
