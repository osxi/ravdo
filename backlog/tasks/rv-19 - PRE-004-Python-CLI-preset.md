---
id: RV-19
title: '[PRE-004] Python CLI preset'
status: Done
assignee:
  - '@rv19'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-25 04:57'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-6
dependencies:
  - RV-16
priority: medium
type: feature
ordinal: 19000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A Python CLI preset: pytest or unittest, ruff, uv/venv notes, 'see your work' = capture the command's output.

## Why (user value)
CLI tools are a named target of the project.

## Scope
Detect pytest vs unittest, uv vs pip.

## Out of scope
Packaging and release.

## Verification
Fixture pyproject install; commands wired.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Preset detects pytest/unittest and ruff
- [x] #2 Installs on a pyproject fixture with commands wired into check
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
Claimed 2026-11-24: claude sonnet medium.

Launched rv19: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0083 (docs/records/cir/0083-python-cli-preset.md).
<!-- SECTION:FINAL_SUMMARY:END -->
