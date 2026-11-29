---
id: RV-224
title: >-
  [PRC-082] The changelog guard ignores headings in code fences and HTML
  comments
status: Done
assignee:
  - '@rv224'
created_date: '2026-11-27 23:18'
updated_date: '2026-11-29 00:41'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 221000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-211.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a changelog whose only second Unreleased heading is inside a fenced block or an HTML comment passes check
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
Approved 2026-11-28 (batch of 12, wave 3): claude sonnet medium. After RV-222 (changelog guard).

Launched rv224: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The changelog guard skips ## lines in closed column-0 fences and HTML comments; fails closed on an open block. CIR-0155. Follow-up RV-240.
<!-- SECTION:FINAL_SUMMARY:END -->
