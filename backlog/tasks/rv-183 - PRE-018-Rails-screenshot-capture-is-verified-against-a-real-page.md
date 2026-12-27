---
id: RV-183
title: '[PRE-018] Rails screenshot capture is verified against a real page'
status: Done
assignee: []
created_date: '2026-11-26T04:39:00Z'
updated_date: '2026-12-27T16:39:28Z'
field_updated_at:
  content: '2026-12-27T16:39:28.031Z'
  status: '2026-12-27T16:39:28.031Z'
labels:
  - P3
  - size-S
  - lane-human
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 180000
workflow_history:
  - at: '2026-12-27T16:39:28Z'
    from: To Do
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-18.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The preset's Playwright command writes a PNG of a running Rails page on a machine with the browser libraries, and the result is recorded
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
On 2026-12-27 the preset's command, npx playwright screenshot http://localhost:3000 reports/shot/page.png, captured a fresh Rails 8.1.4.1 app started with .ravdo/ravdo run. The coordinator looked at that PNG and at one of a scaffold page: both show the page. Debian 13, Playwright's own Chromium. No code change, so no worker, handoff or CIR.
<!-- SECTION:FINAL_SUMMARY:END -->
