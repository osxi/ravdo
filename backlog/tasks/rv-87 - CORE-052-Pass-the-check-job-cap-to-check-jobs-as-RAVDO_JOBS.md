---
id: RV-87
title: '[CORE-052] Pass the check job cap to check jobs as RAVDO_JOBS'
status: In Progress
assignee:
  - '@rv87'
created_date: '2026-10-31 05:01'
updated_date: '2026-11-25 14:29'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: low
type: feature
ordinal: 85000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-63 (CIR in Final Summary when written). check --jobs caps the runner only today.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 check --jobs 2 gives a job RAVDO_JOBS=2 and the command conformance suite pins it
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
Approved 2026-11-25 (batch of 15, wave 3): claude sonnet medium.

Launched rv87: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
