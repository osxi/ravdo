---
id: RV-215
title: '[PRE-029] Python test, lint, format, run and shot say when uv.lock is not used'
status: In Progress
assignee:
  - '@rv215'
created_date: '2026-11-27 22:42'
updated_date: '2026-12-05 18:15'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 212000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-207.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with uv.lock and no uv, each of these commands prints that uv.lock was not used and keeps the exit status of the tool it runs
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 1, presets lane: claude sonnet medium.

Launched rv215: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
