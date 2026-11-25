---
id: RV-78
title: '[CORE-044] SDK boards answer malformed stdin with invalid-input'
status: Done
assignee:
  - '@rv78'
created_date: '2026-10-31 04:25'
updated_date: '2026-11-25 03:17'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: low
type: bug
ordinal: 76000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-59.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 An SDK board given non-JSON stdin for create exits 1 with {error, code: invalid-input}, and a shared conformance check covers it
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
Launched rv78: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0075. SDK and bundled boards answer malformed create stdin with invalid-input; shared conformance check. Follow-up RV-153. Reachable: yes.
<!-- SECTION:FINAL_SUMMARY:END -->
