---
id: RV-124
title: '[PRC-032] Claim workers under the name worker launch uses'
status: Done
assignee:
  - '@rv124'
created_date: '2026-11-09 01:14'
updated_date: '2026-11-09 03:58'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
references:
  - >-
    backlog/tasks/rv-25 -
    HU-001-Human-check-install-into-a-scratch-project-and-run-a-kickoff.md
priority: low
type: docs
ordinal: 121000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 human run 2026-11-08: the coordinator claimed RT-2/RT-3 as @claude-rt2/@claude-rt3 before launching, then needed a fix-up commit to match the names worker launch prints (@rt2/@rt3). delegation.md says launch prints the claim command but does not say to claim after launch or what the assignee name is.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 delegation.md says to claim with the command worker launch prints (after launch) and states the assignee naming rule (@<prefix><N>, or AGENT_NAME when set)
- [x] #2 A claim whose assignee does not match the launched worker name is flagged (check board or launch), or the doc says why it is not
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
Wave 1 (2026-11-08): claude haiku medium, launched from HERDR_WS=w5.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
delegation.md says to claim after launch with the printed line and states the naming rule; a mismatch is documented as not flagged (doc route). CIR-0044.
<!-- SECTION:FINAL_SUMMARY:END -->
