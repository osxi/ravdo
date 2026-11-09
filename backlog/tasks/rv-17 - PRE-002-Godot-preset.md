---
id: RV-17
title: '[PRE-002] Godot preset'
status: Done
assignee:
  - '@rv17'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 04:02'
labels:
  - P2
  - size-M
  - lane-presets
milestone: m-6
dependencies:
  - RV-16
priority: medium
type: feature
ordinal: 17000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A Godot 4 preset: GdUnit4 headless tests, gdtoolkit lint/format, a screenshot command, game roadmap categories, and example project rules (pure sim layer, determinism, content as data).

## Why (user value)
Game projects install with the right commands.

## Scope
Commands via a small wrapper script shipped in the preset; categories GP/UX/AR/AU/CT/AC/DS/EN/HU; debt label playtest-debt. All example rule text is generic, from no specific game.

## Out of scope
Godot version management; shard balancing (stays project-side).

## Verification
Installs into a fixture project.godot and `check` runs the configured commands (with fake Godot on PATH).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The Godot preset installs on a project.godot fixture and its commands are wired into check
- [x] #2 Categories and the playtest-debt label come from the preset
- [x] #3 No text refers to any specific game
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
Wave 2 (2026-11-08): claude sonnet high, launched without HERDR_WS.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged. Godot 4 preset with a GdUnit4/gdtoolkit/shot wrapper, game categories and the playtest-debt label; real toolchain unverified (RV-126). See CIR-0051.
<!-- SECTION:FINAL_SUMMARY:END -->
