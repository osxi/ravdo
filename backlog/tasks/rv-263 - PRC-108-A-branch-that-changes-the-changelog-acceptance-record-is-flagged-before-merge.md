---
id: RV-263
title: >-
  [PRC-108] A branch that changes the changelog acceptance record is flagged
  before merge
status: To Do
assignee: []
created_date: '2026-11-29 04:11'
updated_date: '2026-11-29 19:57'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: feature
ordinal: 260000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-241.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `worker finish` stops and names `.ravdo-changelog.json` when the branch changes it and the coordinator has not said it was reviewed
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
Approved 2026-11-29 (batch 8 of 12, wave 2): claude sonnet medium. Human decision: worker finish takes a per-run --changelog-reviewed flag; the coordinator may pass it after reading the record's diff. Without it, finish stops before merging and names .ravdo-changelog.json. Document it in delegation.md.
<!-- SECTION:NOTES:END -->
