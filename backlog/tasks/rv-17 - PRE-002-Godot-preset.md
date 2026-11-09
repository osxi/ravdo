---
id: RV-17
title: '[PRE-002] Godot preset'
status: In Progress
assignee:
  - '@rv17'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:53'
labels:
  - P2
  - size-M
  - lane-presets
milestone: m-6
dependencies:
  - RV-16
priority: medium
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
- [ ] #1 The Godot preset installs on a project.godot fixture and its commands are wired into check
- [ ] #2 Categories and the playtest-debt label come from the preset
- [ ] #3 No text refers to any specific game
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Wave 2 (2026-11-08): claude sonnet high, launched without HERDR_WS.
<!-- SECTION:NOTES:END -->
