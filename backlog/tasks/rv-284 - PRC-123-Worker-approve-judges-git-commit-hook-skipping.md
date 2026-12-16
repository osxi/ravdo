---
id: RV-284
title: '[PRC-123] Worker approve judges git commit hook skipping'
status: In Progress
assignee:
  - '@rv284'
created_date: '2026-11-29 23:59'
updated_date: '2026-12-16 18:03'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 281000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-260.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git commit -n -m x` and `git commit --no-verify -m x` escalate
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
Approved by the human 2026-12-12 (interactive) as batch 10, wave 2, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv284: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
