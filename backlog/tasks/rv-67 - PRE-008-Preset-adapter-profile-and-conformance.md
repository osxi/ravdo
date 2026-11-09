---
id: RV-67
title: '[PRE-008] Preset adapter profile and conformance'
status: In Progress
assignee:
  - '@rv67'
created_date: '2026-10-31 02:43'
updated_date: '2026-11-09 03:53'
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
- [ ] #1 Bundled generic and synthetic BYO presets pass known-key, command-value, merge-order and project-file-ownership conformance; doctor reports the selected preset.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Wave 2 (2026-11-08): claude opus high, launched without HERDR_WS.
<!-- SECTION:NOTES:END -->
