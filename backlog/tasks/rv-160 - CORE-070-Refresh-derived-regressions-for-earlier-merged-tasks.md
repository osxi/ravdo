---
id: RV-160
title: '[CORE-070] Refresh derived regressions for earlier merged tasks'
status: Done
assignee:
  - '@rv160'
created_date: '2026-11-25 04:54'
updated_date: '2026-11-26 04:08'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: low
type: feature
ordinal: 157000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-82 (CIR-0082): post_merge_fixes and regression update only on a later harvest <ID> or harvest --all; worker finish harvests only its own task, so a fix merged for an older task never updates its record.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 worker finish and close run the derive pass for every stored task, so a fix merged for an older task updates its post_merge_fixes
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
Approved 2026-11-25 (batch of 12, wave 3): claude sonnet medium; starts after RV-166 merges.

Launched rv160: provider claude, model sonnet, effort medium.

2026-11-25 coordinator: merged, check --full green. claude sonnet medium. Reachable: worker finish/close and any telemetry harvest <ID> refresh older tasks. Close-out costs ~7-16s more on this repo (RV-178).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Every harvest derives git outcomes for all stored tasks, so finish/close refresh older tasks' post_merge_fixes. CIR-0109; follow-up RV-178.
<!-- SECTION:FINAL_SUMMARY:END -->
