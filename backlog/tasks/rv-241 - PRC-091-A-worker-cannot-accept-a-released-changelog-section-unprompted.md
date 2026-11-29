---
id: RV-241
title: '[PRC-091] A worker cannot accept a released changelog section unprompted'
status: Done
assignee:
  - '@rv241'
created_date: '2026-11-29 01:04'
updated_date: '2026-11-29 04:11'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: feature
ordinal: 238000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-228.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `worker approve` and the shipped Claude worker settings escalate or deny `.ravdo/ravdo changelog accept`, which the `.ravdo/ravdo` allow rule permits today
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
Approved 2026-11-28 (batch 7 of 12, wave 4): claude sonnet medium. After RV-245 (approvals.py, worker settings). Escalate rather than hard-deny.

2026-11-28 coordinator: RV-242 added `changelog accept <version> --file <path>`; escalate that form too.

Launched rv241: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
worker approve and the shipped Claude worker settings escalate `ravdo changelog` (accept, --file). CIR-0169. Follow-ups RV-263, RV-264, RV-265.
<!-- SECTION:FINAL_SUMMARY:END -->
