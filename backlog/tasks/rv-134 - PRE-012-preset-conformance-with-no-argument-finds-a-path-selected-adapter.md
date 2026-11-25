---
id: RV-134
title: '[PRE-012] preset conformance with no argument finds a path-selected adapter'
status: Done
assignee:
  - '@rv134'
created_date: '2026-11-09 04:13'
updated_date: '2026-11-25 14:45'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-9
dependencies:
  - RV-67
priority: low
type: bug
ordinal: 131000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-67: when init chose a bring-your-own preset executable by path, ravdo.toml records only its name, so ravdo preset conformance with no argument cannot re-resolve it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 No-argument conformance in such a project either finds the adapter or says to pass its path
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
Approved 2026-11-25 (batch of 15, wave 3): codex gpt-6.1-sol medium.

Launched rv134: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0094 (docs/records/cir/0094-preset-conformance-says-to-pass-the-path-of-a-path-selected-preset.md).
<!-- SECTION:FINAL_SUMMARY:END -->
