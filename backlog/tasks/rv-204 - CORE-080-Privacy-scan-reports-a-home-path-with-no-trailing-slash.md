---
id: RV-204
title: '[CORE-080] Privacy scan reports a home path with no trailing slash'
status: In Progress
assignee:
  - '@rv204'
created_date: '2026-11-27 03:32'
updated_date: '2026-11-27 23:24'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 201000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-193.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a line ending in a non-placeholder Linux home directory with no trailing slash is reported, while placeholder ones stay clean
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
Approved 2026-11-27 (batch of 12, wave 3): codex gpt-6.1-sol medium.

Launched rv204: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
