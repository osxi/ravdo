---
id: RV-183
title: '[PRE-018] Rails screenshot capture is verified against a real page'
status: To Do
assignee: []
created_date: '2026-11-26T04:39:00Z'
updated_date: '2026-12-27T15:56:38Z'
field_updated_at:
  content: '2026-12-27T15:56:38.889Z'
labels:
  - P3
  - size-S
  - lane-human
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 180000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-18.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The preset's Playwright command writes a PNG of a running Rails page on a machine with the browser libraries, and the result is recorded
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
