---
id: RV-359
title: '[CORE-092] Board warnings print as a count, with the full list on request'
status: Done
assignee:
  - '@rv359'
created_date: '2026-12-23T17:09:00Z'
updated_date: '2026-12-23T19:53:01Z'
field_updated_at:
  status: '2026-12-23T19:53:01.960Z'
  content: '2026-12-23T19:53:01.960Z'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-10
dependencies: []
priority: medium
type: bug
ordinal: 356000
workflow_history:
  - at: '2026-12-23T19:53:01Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the first migration of an existing project to ravdo v0.3.1 (RV-27). About 500 advisory lines buried ready and check.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ready and check print one line with the number of advisory board warnings and the command that lists them
- [x] #2 that command prints every warning
- [x] #3 board problems that fail ready still print in full
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv359: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
ready and check print the number of advisory board warnings; ready --warnings lists them. Merge 5b121eb; full check and CI green. Not verified: the 500-line board from the migration report.
<!-- SECTION:FINAL_SUMMARY:END -->
