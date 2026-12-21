---
id: RV-314
title: '[PRE-046] The Godot preset''s `smoke` fails when a scene''s script fails to load'
status: In Progress
assignee:
  - '@rv314'
created_date: '2026-12-21 00:02'
updated_date: '2026-12-21 18:01'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 311000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-295.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a scene that fails to load without a `SCRIPT ERROR:` line makes `smoke` exit nonzero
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): presets lane W4, claude sonnet medium. No network.

Launched rv314: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
