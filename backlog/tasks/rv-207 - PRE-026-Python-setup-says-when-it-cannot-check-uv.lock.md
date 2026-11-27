---
id: RV-207
title: '[PRE-026] Python setup says when it cannot check uv.lock'
status: Done
assignee:
  - '@rv207'
created_date: '2026-11-27 03:53'
updated_date: '2026-11-27 22:42'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 204000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-190.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with uv.lock, requirements-dev.txt and no uv, setup installs with pip, exits zero and prints that uv.lock was not used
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
2026-11-26 human: keep the pip fallback and print that uv.lock was not used (do not fail).

Approved 2026-11-27 (batch of 12, wave 1): claude sonnet medium. python-tool: RV-206 and RV-208 run after it.

Launched rv207: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0138 (docs/records/cir/0138-rv-207-python-setup-says-when-it-did-not-use-uv-lock.md). Follow-up RV-215.
<!-- SECTION:FINAL_SUMMARY:END -->
