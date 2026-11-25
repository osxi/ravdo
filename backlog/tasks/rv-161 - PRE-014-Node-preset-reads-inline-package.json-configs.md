---
id: RV-161
title: '[PRE-014] Node preset reads inline package.json configs'
status: In Progress
assignee:
  - '@rv161'
created_date: '2026-11-25 05:07'
updated_date: '2026-11-25 15:09'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 158000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-20 (CIR-0085): node-tool detects eslint/prettier/jest by config file name only.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A package.json with only an eslintConfig key lints via eslint instead of skipping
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
Approved 2026-11-25 (batch of 15, wave 5): codex gpt-6.1-sol medium.

Launched rv161: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
