---
id: RV-258
title: '[PRC-105] Worker approve checks a path attached to a short option'
status: Done
assignee:
  - '@rv258'
created_date: '2026-11-29 03:40'
updated_date: '2026-11-29 22:17'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 255000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-245.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `grep -f/etc/passwd notes.txt` and `git commit -F../x` are not allowed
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
Approved 2026-11-29 (batch 8 of 12, wave 2): claude sonnet high. After RV-269 (approvals.py). Escalate rather than hard-deny.

Launched rv258: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
worker approve escalates a path attached to a short option that can be outside the worktree, clusters included, under any allow rule. CIR-0183. Follow-ups RV-278, RV-279 (P3), RV-280 (P2).
<!-- SECTION:FINAL_SUMMARY:END -->
