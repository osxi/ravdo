---
id: RV-20
title: '[PRE-005] Node/TypeScript preset'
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
ordinal: 20000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A Node/TS preset: package-manager detection (npm/pnpm/yarn/bun), eslint, vitest or jest from package.json scripts.

## Why (user value)
Web and Node projects are a common target.

## Scope
Prefer scripts already in package.json.

## Out of scope
Framework-specific presets (React, Next).

## Verification
Fixture package.json install; commands wired from scripts.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Preset reads test/lint/format scripts from package.json
- [ ] #2 Installs on a package.json fixture with commands wired into check
<!-- AC:END -->
