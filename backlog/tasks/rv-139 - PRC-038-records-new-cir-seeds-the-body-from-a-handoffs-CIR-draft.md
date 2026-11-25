---
id: RV-139
title: '[PRC-038] records new cir seeds the body from a handoff''s CIR draft'
status: In Progress
assignee:
  - '@rv139'
created_date: '2026-11-12 02:56'
updated_date: '2026-11-25 13:43'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies:
  - RV-51
priority: low
type: feature
ordinal: 136000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the RV-51 automation audit (F2): the CIR content is copied from the handoff by hand.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 One command yields a CIR whose body is the handoff's CIR draft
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
Approved 2026-11-25 (batch of 15, wave 1): claude sonnet medium.

Launched rv139: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
