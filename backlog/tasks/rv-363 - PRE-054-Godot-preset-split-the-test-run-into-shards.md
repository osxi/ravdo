---
id: RV-363
title: '[PRE-054] Godot preset: split the test run into shards'
status: In Progress
assignee:
  - '@rv363'
created_date: '2026-12-23T17:10:00Z'
updated_date: '2026-12-23T20:28:21Z'
field_updated_at:
  status: '2026-12-23T20:28:21.693Z'
  assignee: '2026-12-23T20:28:21.693Z'
  content: '2026-12-23T20:28:21.693Z'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-11
dependencies: []
priority: low
ordinal: 360000
workflow_history:
  - at: '2026-12-23T20:28:21Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the first migration of an existing project to ravdo v0.3.1 (RV-27).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 the Godot test command can run its suite in RAVDO_JOBS parallel parts with the same tests and results
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv363: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
