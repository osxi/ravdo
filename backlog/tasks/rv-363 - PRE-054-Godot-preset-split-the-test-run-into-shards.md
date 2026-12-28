---
id: RV-363
title: '[PRE-054] Godot preset: split the test run into shards'
status: Done
assignee:
  - '@rv363'
created_date: '2026-12-23T17:10:00Z'
updated_date: '2026-12-28T15:21:22Z'
field_updated_at:
  status: '2026-12-23T22:08:30.284Z'
  assignee: '2026-12-23T20:28:21.693Z'
  content: '2026-12-28T15:21:22.366Z'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-11
dependencies: []
priority: low
type: feature
ordinal: 360000
workflow_history:
  - at: '2026-12-23T20:28:21Z'
    from: To Do
    status: In Progress
  - at: '2026-12-23T22:08:30Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the first migration of an existing project to ravdo v0.3.1 (RV-27).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 the Godot test command can run its suite in RAVDO_JOBS parallel parts with the same tests and results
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
Launched rv363: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
godot-tool test --shards runs the suite in RAVDO_JOBS parts, off by default (CDR-0042). Merge 4aa2003; full check and CI green. With real Godot 4.7.2 and GdUnit4 the same 11 test cases ran single and in 3 shards. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
