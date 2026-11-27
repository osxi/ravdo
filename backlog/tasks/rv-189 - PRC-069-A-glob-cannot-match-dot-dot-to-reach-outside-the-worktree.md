---
id: RV-189
title: '[PRC-069] A glob cannot match dot-dot to reach outside the worktree'
status: Done
assignee:
  - '@rv189'
created_date: '2026-11-26 19:19'
updated_date: '2026-11-27 04:06'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 186000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-174.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `cat .?/x` and `cat .[.]/x` are not allowed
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
Approved 2026-11-26 (batch of 12, wave 2): claude sonnet medium. Runs after RV-196 (same approvals.py).

Launched rv189: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0133. A glob that can match .. (cat .?/x, cat .[.]/x) escalates instead of being allowed. Follow-up RV-210.
<!-- SECTION:FINAL_SUMMARY:END -->
