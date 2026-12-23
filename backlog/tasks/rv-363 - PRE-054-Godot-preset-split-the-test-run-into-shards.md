---
id: RV-363
title: '[PRE-054] Godot preset: split the test run into shards'
status: To Do
assignee: []
created_date: '2026-12-23 17:10'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-11
dependencies: []
priority: low
ordinal: 360000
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
