---
id: RV-285
title: >-
  [PRC-124] Worker approve judges a git commit that opens the editor without a
  typed option
status: In Progress
assignee:
  - '@rv285'
created_date: '2026-11-29 23:59'
updated_date: '2026-12-19 22:54'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 282000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-260.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git commit` with no message source escalates, or the policy docs record why it stays allowed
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
Approved by the human 2026-12-12 (interactive) as batch 10, wave 4, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv285: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
