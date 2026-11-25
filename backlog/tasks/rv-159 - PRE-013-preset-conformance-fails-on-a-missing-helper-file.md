---
id: RV-159
title: '[PRE-013] preset conformance fails on a missing helper file'
status: In Progress
assignee:
  - '@rv159'
created_date: '2026-11-25 04:25'
updated_date: '2026-11-25 14:46'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-9
dependencies: []
priority: low
type: feature
ordinal: 156000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-127: presets.md now documents helpers under framework/presets/<name>/, called as sh .ravdo/presets/<name>/<tool>; nothing checks the path exists.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A synthetic preset whose command names a missing helper makes ravdo preset conformance exit non-zero and name the path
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
Approved 2026-11-25 (batch of 15, wave 4): claude sonnet medium.

Launched rv159: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
