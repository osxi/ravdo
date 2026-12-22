---
id: RV-322
title: '[PRE-047] Python setup installs requirements-dev.txt in a venv without pip'
status: Done
assignee:
  - '@rv322'
created_date: '2026-12-21 16:50'
updated_date: '2026-12-22 21:06'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 319000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-307.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 in a venv created by uv without pip, setup installs requirements-dev.txt
- [x] #2 after setup with a requirements-dev.txt, a src-layout project's tests import its package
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
Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W3, sonnet medium; RV-329 folds in at RV-336. Synthetic local packages only, no network.

Folded in from RV-329 (RV-336): after setup with a requirements-dev.txt, a src-layout project's tests import its package

Launched rv322: provider claude, model sonnet, effort medium.

The human extended CDR-0026 and CDR-0029 to requirements-dev.txt on 2026-12-22.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0244 (docs/records/cir/0244-rv-322-python-setup-installs-requirements-dev-txt-without-pip-and-links-a-src-layout.md). Review-debt: the human decides whether CDR-0026 and CDR-0029 extend to requirements-dev.txt.
<!-- SECTION:FINAL_SUMMARY:END -->
