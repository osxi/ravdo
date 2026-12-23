---
id: RV-352
title: '[EN-015] Fast suite under 60s: the remaining heavy modules'
status: Done
assignee:
  - '@rv352'
created_date: '2026-12-22T23:18:00Z'
updated_date: '2026-12-23T22:41:08Z'
field_updated_at:
  status: '2026-12-23T22:41:08.251Z'
  assignee: '2026-12-23T19:58:05.337Z'
  content: '2026-12-23T22:41:08.251Z'
labels:
  - P3
  - size-M
  - lane-core
milestone: m-11
dependencies: []
priority: low
type: feature
ordinal: 349000
workflow_history:
  - at: '2026-12-23T19:58:05Z'
    from: To Do
    status: In Progress
  - at: '2026-12-23T22:41:08Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-350.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 the fast suite uses less CPU with no test removed, and its idle time on 4 cores is measured (the 60s goal was dropped by the human, 2026-12-23)
- [x] #2 the suite limits in ravdo.toml match the measured times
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
Launched rv352: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The fast suite uses about 20% less CPU and takes 86 to 91 s idle; limits are 110 s fast and 260 s full. Merge 0f24479; full check and CI green on Linux and macOS. The 60 s goal was dropped by the human. CIR-0261.
<!-- SECTION:FINAL_SUMMARY:END -->
