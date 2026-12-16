---
id: RV-279
title: '[PRC-118] Worker approve knows which git commit short options take a message'
status: In Progress
assignee:
  - '@rv279'
created_date: '2026-11-29 22:17'
updated_date: '2026-12-16 18:55'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 276000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-258.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git commit -madd/remove` is allowed while `git commit -F/etc/x` still escalates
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
Approved by the human 2026-12-12 (interactive) as batch 10, wave 3, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv279: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
