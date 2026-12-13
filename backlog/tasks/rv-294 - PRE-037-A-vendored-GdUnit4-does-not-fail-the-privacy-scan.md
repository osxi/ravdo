---
id: RV-294
title: '[PRE-037] A vendored GdUnit4 does not fail the privacy scan'
status: To Do
assignee: []
created_date: '2026-12-13 23:39'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-6
dependencies: []
priority: medium
type: bug
ordinal: 291000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-126.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `check` passes on a fresh Godot project with GdUnit4 6.2.3 in `addons/` and no hand edit (related to RV-291, not in its criteria).
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
