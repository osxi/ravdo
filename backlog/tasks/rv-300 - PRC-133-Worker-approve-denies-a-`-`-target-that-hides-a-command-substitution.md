---
id: RV-300
title: >-
  [PRC-133] Worker approve denies a `>&` target that hides a command
  substitution
status: In Progress
assignee:
  - '@rv300'
created_date: '2026-12-16 18:03'
updated_date: '2026-12-20 22:43'
labels:
  - P1
  - size-S
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 297000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-292.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `--once` is refused for `cat a >&'$''(git push)'`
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 1, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv300: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
