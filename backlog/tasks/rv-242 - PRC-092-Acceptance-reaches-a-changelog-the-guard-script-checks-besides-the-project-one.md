---
id: RV-242
title: >-
  [PRC-092] Acceptance reaches a changelog the guard script checks besides the
  project one
status: Done
assignee:
  - '@rv242'
created_date: '2026-11-29 01:04'
updated_date: '2026-11-29 03:33'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 239000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-228.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a reviewed correction in a file guarded only by `changelog_check.py <file>` can be accepted by a documented command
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
Approved 2026-11-28 (batch 7 of 12, wave 3): claude sonnet medium. After RV-243 (changelog accept).

Launched rv242: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
`changelog accept <version> --file <path>` accepts a correction in another guarded changelog. CIR-0165. Follow-ups RV-256, RV-257.
<!-- SECTION:FINAL_SUMMARY:END -->
