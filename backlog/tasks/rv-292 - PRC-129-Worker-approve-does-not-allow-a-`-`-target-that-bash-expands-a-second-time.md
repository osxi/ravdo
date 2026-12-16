---
id: RV-292
title: >-
  [PRC-129] Worker approve does not allow a `>&` target that bash expands a
  second time
status: Done
assignee:
  - '@rv292'
created_date: '2026-12-13 23:35'
updated_date: '2026-12-16 18:04'
labels:
  - P0
  - size-S
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 289000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-281.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `cat a >&\$\(git\ push\)`, `cat a >&'$''(echo ran)'`, `cat a >&'$HOME/x'` and `cat a >&'a?'` are not allowed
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
Approved by the human 2026-12-13 (interactive) as batch 10 slice 13, wave 2 approvals lane before RV-284: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv292: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
worker approve escalates a quoted or escaped >& target (bash expands it twice). CIR-0203. Follow-ups RV-299, RV-300.
<!-- SECTION:FINAL_SUMMARY:END -->
