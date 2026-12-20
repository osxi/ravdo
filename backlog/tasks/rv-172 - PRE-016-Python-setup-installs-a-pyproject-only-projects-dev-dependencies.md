---
id: RV-172
title: '[PRE-016] Python setup installs a pyproject-only project''s dev dependencies'
status: Done
assignee:
  - '@rv172'
created_date: '2026-11-26 03:47'
updated_date: '2026-12-20 22:40'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 169000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 In a virtual environment, ravdo setup installs the declared dev dependencies of a project with only pyproject.toml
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
Approved by the human 2026-12-12 (interactive) as batch 10, wave 4, presets lane: claude sonnet medium.

Launched rv172: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Python setup in a venv installs a pyproject-only project's dev extra/group and runtime dependencies with plain pip. CIR-0211, CDR-0023. Follow-ups RV-307, RV-308, RV-309.
<!-- SECTION:FINAL_SUMMARY:END -->
