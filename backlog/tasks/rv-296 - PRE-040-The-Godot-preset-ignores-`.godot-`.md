---
id: RV-296
title: '[PRE-040] The Godot preset ignores `.godot/`'
status: Done
assignee:
  - '@rv296'
created_date: '2026-12-13 23:39'
updated_date: '2026-12-21 00:34'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 293000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-126.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 after `init` and `check` in a project with no `.gitignore`, `git status` lists no `.godot/` files.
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 3, Godot/tests lane: codex gpt-6.1-sol medium. Skip the Codex update prompt (Esc), never update.

Launched rv296: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
init/upgrade add /.godot/ to the managed ignore block for the godot preset (CIR-0219). Verified with real git/init/check and a fake Godot. Codex gpt-6.1-sol medium. Reachable via init and upgrade.
<!-- SECTION:FINAL_SUMMARY:END -->
