---
id: RV-366
title: '[PRE-055] Python time budgets skip listed tests under pytest-xdist'
status: Done
assignee:
  - '@rv366'
created_date: '2026-12-23T18:31:00Z'
updated_date: '2026-12-28T15:21:23Z'
field_updated_at:
  status: '2026-12-23T22:08:31.289Z'
  assignee: '2026-12-23T21:25:05.032Z'
  content: '2026-12-28T15:21:23.289Z'
labels:
  - P3
milestone: m-11
dependencies: []
priority: low
type: bug
ordinal: 363000
workflow_history:
  - at: '2026-12-23T21:25:05Z'
    from: To Do
    status: In Progress
  - at: '2026-12-23T22:08:31Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-351. xdist workers do not see the skip list; a Known limitation in presets.md.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 With -n 2, a listed test does not run in the fast tier and check passes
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
Launched rv366: provider claude, model sonnet, effort medium, headless launcher. Verified by the coordinator with pytest 9.2.0, with and without xdist.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Python time budgets work under pytest-xdist. Merge d181437; full check green, and tried with real pytest 9.2.0 with and without xdist. That merge's hosted macOS run failed on an unrelated headless launcher race, fixed in 8458220. Not verified: ssh and socket workers. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
