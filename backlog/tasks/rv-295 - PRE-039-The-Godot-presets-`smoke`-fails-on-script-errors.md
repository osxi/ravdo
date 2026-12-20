---
id: RV-295
title: '[PRE-039] The Godot preset''s `smoke` fails on script errors'
status: To Do
assignee: []
created_date: '2026-12-13 23:39'
updated_date: '2026-12-20 22:43'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-6
dependencies: []
priority: medium
type: bug
ordinal: 292000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-126.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `smoke` exits non-zero when the main scene's script has a parse error (today exit 0).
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 2, Godot/tests lane: claude sonnet medium. Real Godot 4.7.2 is installed.
<!-- SECTION:NOTES:END -->
