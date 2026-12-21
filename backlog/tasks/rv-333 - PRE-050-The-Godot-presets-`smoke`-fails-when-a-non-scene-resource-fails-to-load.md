---
id: RV-333
title: >-
  [PRE-050] The Godot preset's `smoke` fails when a non-scene resource fails to
  load
status: To Do
assignee: []
created_date: '2026-12-21 18:32'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 330000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-314.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a scene referencing a missing texture or `.tres` makes `smoke` exit nonzero
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
