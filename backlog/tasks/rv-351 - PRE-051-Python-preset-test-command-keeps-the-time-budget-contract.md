---
id: RV-351
title: '[PRE-051] Python preset test command keeps the time budget contract'
status: Done
assignee:
  - '@rv351'
created_date: '2026-12-22 18:07'
updated_date: '2026-12-23 18:31'
labels:
  - P3
milestone: m-1
dependencies: []
priority: low
type: feature
ordinal: 348000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-81.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 in a Python preset project with [check.time_budget] set, check warns on a seeded slow test and skips a listed one without project-written runner code
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv351: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The python preset's test command keeps the time budget contract with pytest or unittest, with uv or without. Merged as 21a1fae; check --full and hosted CI passed, macOS included. pytest 9.2.0 and uv 0.13.10 were run by hand; the pytest tests skip where pytest is missing. No CIR needed (CDR-0038). Follow-up: PRE-055.
<!-- SECTION:FINAL_SUMMARY:END -->
