---
id: RV-308
title: '[PRE-044] Python setup reads uv''s legacy dev-dependencies'
status: Done
assignee:
  - '@rv308'
created_date: '2026-12-20 22:40'
updated_date: '2026-12-21 17:20'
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
- [x] #1 setup installs the entries of [tool.uv] dev-dependencies in a pyproject-only project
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): presets lane W2, codex gpt-6.1-sol medium. No network: synthetic local stub packages only.

Launched rv308: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0228 (docs/records/cir/0228-rv-308-python-setup-installs-uv-s-legacy-dev-dependencies.md). No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
