---
id: RV-291
title: >-
  [PRE-036] The Godot preset finds gdtoolkit itself and names a missing GdUnit4
  addon
status: Done
assignee:
  - '@rv291'
created_date: '2026-12-12 16:34'
updated_date: '2026-12-16 18:04'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-6
dependencies:
  - RV-126
priority: medium
type: feature
ordinal: 288000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from the RV-126 toolchain discussion (2026-12-12). Godot stays a prerequisite the user installs; GdUnit4 is a project addon committed under addons/gdUnit4/; gdtoolkit (Godot 4 needs 4.x) can be resolved by ravdo. Today a missing gdlint fails as a raw xargs error and a missing addon as a Godot script error. Sequence after RV-126 so the real-toolchain run settles the GdUnit4 flags first.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 lint and format use gdlint/gdformat from PATH, else run them through uvx with a pinned gdtoolkit 4.x spec (overridable, e.g. GDTOOLKIT_SPEC), else fail with one line naming the install command
- [x] #2 test with no addons/gdUnit4 fails with one line saying how to add the addon, before Godot runs; doctor reports the same
- [x] #3 an opt-in godot-tool setup downloads one pinned GdUnit4 release into addons/ only when run, and never overwrites an existing addon
- [x] #4 godot-tool header and presets docs say Godot is a user prerequisite, GdUnit4 is committed with the project, and how gdtoolkit is found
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
Approved by the human 2026-12-12 (interactive) as batch 10, wave 2, presets lane: claude sonnet medium. Network allowed for the opt-in GdUnit4 download test only.

Launched rv291: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Godot preset resolves gdtoolkit (PATH, then uvx 4.5.0), names a missing GdUnit4 addon in test and doctor, and has an opt-in godot-tool setup. CIR-0204, CDR-0019, CDR-0020. Follow-ups RV-301, RV-302.
<!-- SECTION:FINAL_SUMMARY:END -->
