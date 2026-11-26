---
id: RV-152
title: '[PRC-049] Board and records conformance check a declared paths capability'
status: Done
assignee:
  - '@rv152'
created_date: '2026-11-25 03:14'
updated_date: '2026-11-26 04:13'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 149000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-148 (CDR-0004): conformance does not exercise paths.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 board and records conformance fail an adapter that advertises an absolute or .. path
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
- [ ] #6 check --full is green
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-25 (batch of 12, wave 3): claude sonnet medium.

Launched rv152: provider claude, model sonnet, effort medium.

2026-11-25 coordinator: merged (CHANGELOG conflict resolved by keeping both); check --full green. claude sonnet medium. Reachable: ravdo board|records conformance.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Conformance fails an adapter advertising an absolute, .., backslash or empty path. CIR-0111; follow-up RV-179.
<!-- SECTION:FINAL_SUMMARY:END -->
