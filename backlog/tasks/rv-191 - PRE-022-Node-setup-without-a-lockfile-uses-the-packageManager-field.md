---
id: RV-191
title: '[PRE-022] Node setup without a lockfile uses the packageManager field'
status: In Progress
assignee:
  - '@rv191'
created_date: '2026-11-26 19:27'
updated_date: '2026-12-23 18:31'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 188000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-185.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with no lockfile and package.json naming pnpm in packageManager, setup runs pnpm install and writes no package-lock.json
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
Launched rv191: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
