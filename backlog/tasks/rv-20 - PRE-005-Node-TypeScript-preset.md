---
id: RV-20
title: '[PRE-005] Node/TypeScript preset'
status: In Progress
assignee:
  - '@rv20'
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
Claimed 2026-11-24: claude sonnet medium.

Launched rv20: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
