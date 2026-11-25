---
id: RV-87
title: '[CORE-052] Pass the check job cap to check jobs as RAVDO_JOBS'
status: Done
assignee:
  - '@rv87'
created_date: '2026-10-31 05:01'
updated_date: '2026-11-25 14:41'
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
- [x] #1 check --jobs 2 gives a job RAVDO_JOBS=2 and the command conformance suite pins it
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
Approved 2026-11-25 (batch of 15, wave 3): claude sonnet medium.

Launched rv87: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0092 (docs/records/cir/0092-check-jobs-n-gives-each-check-job-ravdo-jobs.md).
<!-- SECTION:FINAL_SUMMARY:END -->
