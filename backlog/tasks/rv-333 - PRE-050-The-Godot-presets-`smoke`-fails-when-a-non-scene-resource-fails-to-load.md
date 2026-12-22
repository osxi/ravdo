---
id: RV-333
title: >-
  [PRE-050] The Godot preset's `smoke` fails when a non-scene resource fails to
  load
status: Done
assignee: []
created_date: '2026-12-21 18:32'
updated_date: '2026-12-22 17:06'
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

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Pruned 2026-12-22 in RV-336 (plan approved by the human). Won't fix: recorded as a line under Known limitations in framework/docs/process/presets.md.
<!-- SECTION:FINAL_SUMMARY:END -->
