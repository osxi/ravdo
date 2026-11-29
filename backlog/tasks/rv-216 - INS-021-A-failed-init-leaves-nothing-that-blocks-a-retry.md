---
id: RV-216
title: '[INS-021] A failed init leaves nothing that blocks a retry'
status: Done
assignee:
  - '@rv216'
created_date: '2026-11-27 22:59'
updated_date: '2026-11-29 02:13'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 213000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-202.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 when init raises after copying the framework, no `.ravdo/` or `ravdo.toml` that init created remains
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
Approved 2026-11-28 (batch of 12, wave 3): claude sonnet medium. After RV-234 (init).

Launched rv216: provider claude, model sonnet, effort medium.

Human accepted as built 2026-11-28 (batch 7 approval); review-debt cleared.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A failed init before its install commit undoes what it wrote; a later failure keeps the commit (review-debt). CIR-0158. Follow-ups RV-246, RV-247.
<!-- SECTION:FINAL_SUMMARY:END -->
