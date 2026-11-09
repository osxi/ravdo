---
id: RV-16
title: '[PRE-001] Preset mechanism and the generic preset'
status: Done
assignee:
  - '@rv16'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:57'
labels:
  - P1
  - size-M
  - lane-presets
milestone: m-6
dependencies:
  - RV-2
priority: high
type: feature
ordinal: 16000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
presets/*.toml supply commands, check jobs, roadmap categories, lanes, hotspot examples, gate wording and a project-rules text; init merges the chosen preset into ravdo.toml.

## Why (user value)
A new project gets working format/lint/test/run commands for its stack from day one.

## Scope
Preset file format and loader; `generic` preset (no commands, categories EN/HU); a test that every preset only uses known config keys and every command string is non-empty or absent.

## Out of scope
Individual stack presets (PRE-002..006).

## Verification
Unit tests for the loader, merge order (defaults < preset < answers) and key validation.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 init merges the selected preset into ravdo.toml (defaults < preset < answers)
- [ ] #2 A generic preset exists and a test validates every preset's keys
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0036. Merged with check --full green.
<!-- SECTION:FINAL_SUMMARY:END -->
