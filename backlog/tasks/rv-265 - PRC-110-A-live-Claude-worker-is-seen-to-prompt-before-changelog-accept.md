---
id: RV-265
title: '[PRC-110] A live Claude worker is seen to prompt before changelog accept'
status: In Progress
assignee:
  - '@rv265'
created_date: '2026-11-29 04:11'
updated_date: '2026-12-06 03:21'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: chore
ordinal: 262000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-241.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a captured pane from a worker launched with the shipped settings shows a prompt for `.ravdo/ravdo changelog accept`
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 3, approvals lane after RV-283 (live Claude worker pane): claude sonnet medium. Never in the same wave as RV-170.

Launched rv265: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
