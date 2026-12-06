---
id: RV-274
title: '[INS-030] A half-upgraded tree names its restore command on the next run'
status: Done
assignee:
  - '@rv274'
created_date: '2026-11-29 21:36'
updated_date: '2026-12-06 03:21'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 271000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-262.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 after an upgrade stopped with no visible output (closed terminal or SIGKILL), the next upgrade or doctor prints the restore command instead of only asking to commit or stash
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 2, install lane: claude sonnet medium.

Launched rv274: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A stopped upgrade leaves a marker in the git directory; the next upgrade or doctor names the restore command. CIR-0193. Follow-up RV-289 (P3).
<!-- SECTION:FINAL_SUMMARY:END -->
