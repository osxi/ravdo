---
id: RV-194
title: '[PRE-023] Rails system tests are verified in a real browser'
status: Done
assignee: []
created_date: '2026-11-26T20:11:00Z'
updated_date: '2026-12-27T16:39:29Z'
field_updated_at:
  content: '2026-12-27T16:39:29.883Z'
  status: '2026-12-27T16:39:29.883Z'
labels:
  - P3
  - size-S
  - lane-human
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 191000
workflow_history:
  - at: '2026-12-27T16:39:29Z'
    from: To Do
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-182.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 in a fresh Rails app with the generated headless Chrome driver, `ravdo test --full` runs a passing system test on a machine with Chrome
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
On 2026-12-27 the human allowed the coordinator to run this lane-human check itself on a machine with a virtual display (xvfb) and Chromium installed with apt, in throwaway projects only, and to close it when the criterion is met.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
On 2026-12-27 .ravdo/ravdo test --full in a fresh Rails 8.1.4.1 app (minitest) ran the generated system test in Debian's Chromium 156 with the generated headless Chrome driver unchanged: 8 runs, 0 failures; test without --full ran 7, without the system test. The same test with a wrong heading failed, as it should. Rails generates the system test commented out, so it was uncommented first. The rspec path was not tried. No code change, so no worker, handoff or CIR.
<!-- SECTION:FINAL_SUMMARY:END -->
