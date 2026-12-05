---
id: RV-283
title: >-
  [PRC-122] Shipped worker settings prompt for the git options the policy
  escalates
status: Done
assignee:
  - '@rv283'
created_date: '2026-11-29 23:58'
updated_date: '2026-12-05 18:46'
labels:
  - P1
  - size-S
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 280000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-260.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a live Claude worker with the shipped settings prompts before `git commit -m x --amend`, or the docs state that it cannot be made to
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
Human 2026-11-29: P1, first in line for the next batch, not batch 8. Needs a live worker test.

Approved by the human 2026-12-05 (interactive) as batch 9, wave 1, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.

Launched rv283: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped Claude worker settings ask before the long git options worker approve escalates; live headless run confirmed --amend is held and a plain commit runs. CIR-0189. Follow-up RV-288 (P3).
<!-- SECTION:FINAL_SUMMARY:END -->
