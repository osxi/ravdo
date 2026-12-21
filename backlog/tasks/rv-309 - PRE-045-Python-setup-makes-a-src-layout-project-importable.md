---
id: RV-309
title: '[PRE-045] Python setup makes a src-layout project importable'
status: Done
assignee:
  - '@rv309'
created_date: '2026-12-20 22:40'
updated_date: '2026-12-21 18:02'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 306000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-172.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 after setup, the tests of a pyproject-only src-layout project import its package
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): presets lane W3, claude sonnet medium. No network: synthetic local stub packages only.

Launched rv309: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0231 (docs/records/cir/0231-rv-309-python-setup-makes-a-src-layout-project-importable.md). CDR-0029 accepted. Follow-up RV-329.
<!-- SECTION:FINAL_SUMMARY:END -->
