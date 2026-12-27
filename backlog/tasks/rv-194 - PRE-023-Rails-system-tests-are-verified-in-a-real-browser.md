---
id: RV-194
title: '[PRE-023] Rails system tests are verified in a real browser'
status: To Do
assignee: []
created_date: '2026-11-26T20:11:00Z'
updated_date: '2026-12-27T15:56:39Z'
field_updated_at:
  content: '2026-12-27T15:56:39.790Z'
labels:
  - P3
  - size-S
  - lane-human
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 191000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-182.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 in a fresh Rails app with the generated headless Chrome driver, `ravdo test --full` runs a passing system test on a machine with Chrome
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
On 2026-12-27 the human allowed the coordinator to run this lane-human check itself on a machine with a virtual display (xvfb) and Chromium installed with apt, in throwaway projects only, and to close it when the criterion is met.
<!-- SECTION:NOTES:END -->
