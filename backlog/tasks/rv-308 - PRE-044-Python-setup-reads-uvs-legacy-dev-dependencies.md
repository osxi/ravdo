---
id: RV-308
title: '[PRE-044] Python setup reads uv''s legacy dev-dependencies'
status: In Progress
assignee:
  - '@rv308'
created_date: '2026-12-20 22:40'
updated_date: '2026-12-21 16:51'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 305000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-172.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 setup installs the entries of [tool.uv] dev-dependencies in a pyproject-only project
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): presets lane W2, codex gpt-6.1-sol medium. No network: synthetic local stub packages only.

Launched rv308: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
