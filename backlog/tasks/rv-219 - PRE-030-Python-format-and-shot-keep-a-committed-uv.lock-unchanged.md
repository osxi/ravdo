---
id: RV-219
title: '[PRE-030] Python format and shot keep a committed uv.lock unchanged'
status: Done
assignee:
  - '@rv219'
created_date: '2026-11-27 23:06'
updated_date: '2026-12-06 03:21'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: bug
ordinal: 216000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-206.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with a stale uv.lock, the python preset's format and shot leave it byte for byte unchanged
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 2, presets lane after RV-215: claude sonnet medium.

Launched rv219: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Python format and shot run uv --locked, so a stale uv.lock fails them and stays unchanged. CIR-0192. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
