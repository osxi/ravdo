---
id: RV-73
title: '[PRE-009] A detected stack selects its preset'
status: Done
assignee:
  - '@coordinator'
created_date: '2026-10-31 04:16'
updated_date: '2026-11-09 03:58'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-3
dependencies: []
priority: medium
type: feature
ordinal: 71000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-3: presets consume the detected [project] stack.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 init on a project with a stack marker selects that stack's preset; generic otherwise
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Already implemented by presets.choose; added end-to-end tests for rust-preset and generic-fallback selection. CIR-0050.
<!-- SECTION:FINAL_SUMMARY:END -->
