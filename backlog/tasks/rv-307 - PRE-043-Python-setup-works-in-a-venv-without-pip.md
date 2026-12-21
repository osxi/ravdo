---
id: RV-307
title: '[PRE-043] Python setup works in a venv without pip'
status: In Progress
assignee:
  - '@rv307'
created_date: '2026-12-20 22:40'
updated_date: '2026-12-21 16:26'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 304000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-172.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 in a venv created by uv, setup installs the dev dependencies of a pyproject-only project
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): presets lane W1, claude sonnet medium. No network: tests use synthetic local stub packages built in tmp (no PyPI); uv venv creation is local.

Launched rv307: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
