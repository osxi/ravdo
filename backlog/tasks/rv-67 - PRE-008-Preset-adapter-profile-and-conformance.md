---
id: RV-67
title: '[PRE-008] Preset adapter profile and conformance'
status: In Progress
assignee:
  - '@rv67'
created_date: '2026-10-31 02:43'
updated_date: '2026-11-09 04:06'
labels:
  - P1
  - size-M
  - lane-presets
milestone: m-9
dependencies:
  - RV-59
  - RV-16
priority: high
ordinal: 67000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 presets gap: supplement RV-16, which implements the TOML loader. After ADR-0007 acceptance, expose generic/stack presets through a versioned describe profile with a BYO path and conformance, preserving defaults < preset < answers.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Bundled generic and synthetic BYO presets pass known-key, command-value, merge-order and project-file-ownership conformance; doctor reports the selected preset.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Wave 2 (2026-11-08): claude opus high, launched without HERDR_WS.

Preset profile (protocol 1): capabilities + describe {name} -> {preset, config}; bundled TOML presets served by ravdo-preset-toml (in process, identical executable). --preset resolves .toml file, executable path, or name (project plugin dir, bundled, PATH), no fallback. ravdo preset conformance [name|path] checks describe read-only, known keys, command values, init loads it, merge order via install.config_text, project-file ownership via init.apply_blocks, plus shared ADR-0007 checks. Doctor reads the # Preset: header (no adapter calls). Tests: tests/test_preset_profile.py, fixture tests/fixtures/ravdo-preset-synthetic.
<!-- SECTION:NOTES:END -->
