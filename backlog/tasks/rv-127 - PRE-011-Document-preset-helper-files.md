---
id: RV-127
title: '[PRE-011] Document preset helper files'
status: Done
assignee:
  - '@rv127'
created_date: '2026-11-09 04:01'
updated_date: '2026-11-25 04:27'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-9
dependencies:
  - RV-67
priority: medium
type: docs
ordinal: 124000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-17: the Godot preset ships a helper script in framework/presets/godot/ and calls it as sh .ravdo/presets/godot/godot-tool. That convention is unwritten; RV-67 owns the preset format and should absorb or replace it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 presets.md states where a preset's helper files live and how its commands reference them
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed 2026-11-24: claude haiku medium.

Launched rv127: provider claude, model haiku, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0080 (docs/records/cir/0080-presets-document-where-helper-files-live.md). Follow-up RV-159.
<!-- SECTION:FINAL_SUMMARY:END -->
