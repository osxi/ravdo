---
id: RV-260
title: >-
  [PRC-107] Worker approve judges typed git options that write files or rewrite
  history
status: In Progress
assignee:
  - '@rv260'
created_date: '2026-11-29 03:40'
updated_date: '2026-11-29 22:49'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 257000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-245.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git add -f x`, `git commit --amend -m x` and `git diff --output=x` escalate
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-29 (batch 8 of 12, wave 4): claude sonnet high. After RV-270 (approvals.py). Escalate rather than hard-deny.

Launched rv260: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
