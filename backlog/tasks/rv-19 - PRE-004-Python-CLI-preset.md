---
id: RV-19
title: '[PRE-004] Python CLI preset'
status: To Do
assignee: []
created_date: '2026-10-30 03:11'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-6
dependencies:
  - RV-16
priority: medium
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
- [ ] #1 Preset detects pytest/unittest and ruff
- [ ] #2 Installs on a pyproject fixture with commands wired into check
<!-- AC:END -->
