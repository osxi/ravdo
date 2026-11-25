---
id: RV-154
title: '[PRC-050] worker launch confirms the contract was submitted'
status: Done
assignee:
  - '@rv155'
created_date: '2026-11-25 03:19'
updated_date: '2026-11-25 04:15'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 151000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found 2026-11-24 (RV-132, claude haiku): launch reported success but the contract sat unsent in the input box for ~10 minutes until the coordinator pressed Enter.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 launch verifies the agent left idle after the contract and re-sends Enter once, or reports agent_not_ready
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
- [x] #6 check --full is green
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed 2026-11-24: done by the RV-155 worker (claude sonnet high).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0077 (docs/records/cir/0077-worker-exit-answers-the-background-work-dialog-launch-confirms-submission.md). Follow-up RV-156.
<!-- SECTION:FINAL_SUMMARY:END -->
