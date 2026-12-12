---
id: RV-126
title: '[PRE-010] Run the Godot preset against a real Godot 4 toolchain'
status: In Progress
assignee:
  - '@rv126'
created_date: '2026-11-09 04:01'
updated_date: '2026-12-12 17:14'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-6
dependencies:
  - RV-17
priority: medium
type: human
ordinal: 123000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-17: the godot-tool wrapper was tested only with fake godot, gdlint and gdformat. Unconfirmed: GdUnit4 headless arguments, first-run --import, movie-maker flags, and GdUnit4 exit code 101 (warnings).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 test, lint and shot succeed on a real Godot 4 project with GdUnit4 and gdtoolkit, with at least one test and a frame written under reports/shot/
- [ ] #2 Flags that differ from the wrapper are corrected in godot-tool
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
2026-12-12: the only machine prerequisite beyond Godot 4 is gdtoolkit 4.x (uv tool install "gdtoolkit==4.*"). GdUnit4 goes into the scratch Godot project's addons/gdUnit4/, not the system. Packaging of both is RV-291.

Approved by the human 2026-12-12 (interactive) as batch 10, wave 1, presets lane: claude sonnet high. Worker may use the network to fetch GdUnit4 into a scratch Godot project only (human 2026-12-12); godot and gdtoolkit are installed.

Launched rv126: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
