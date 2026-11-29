---
id: RV-240
title: >-
  [PRC-090] The changelog guard reports a release heading hidden by a mispaired
  fence
status: In Progress
assignee:
  - '@rv240'
created_date: '2026-11-29 00:40'
updated_date: '2026-11-29 02:14'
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
- [ ] #1 a changelog where two stray fence markers enclose the heading of a tagged release section does not pass check silently
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-28 (batch 7 of 12, wave 1): claude sonnet medium. Changelog guard: RV-243, RV-242 run after it.

Launched rv240: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
