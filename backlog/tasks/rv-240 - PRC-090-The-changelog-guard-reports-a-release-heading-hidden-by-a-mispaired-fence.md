---
id: RV-240
title: >-
  [PRC-090] The changelog guard reports a release heading hidden by a mispaired
  fence
status: Done
assignee:
  - '@rv240'
created_date: '2026-11-29 00:40'
updated_date: '2026-11-29 02:33'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 237000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-224.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a changelog where two stray fence markers enclose the heading of a tagged release section does not pass check silently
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
Approved 2026-11-28 (batch 7 of 12, wave 1): claude sonnet medium. Changelog guard: RV-243, RV-242 run after it.

Launched rv240: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Hidden tagged release headings now fail the changelog guard. CIR-0162. Follow-ups RV-250, RV-251. CDR candidate dismissed (covered by CIR-0155's fail-closed choice).
<!-- SECTION:FINAL_SUMMARY:END -->
