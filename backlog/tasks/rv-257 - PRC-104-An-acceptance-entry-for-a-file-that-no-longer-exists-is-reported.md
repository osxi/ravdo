---
id: RV-257
title: '[PRC-104] An acceptance entry for a file that no longer exists is reported'
status: Done
assignee:
  - '@rv257'
created_date: '2026-11-29 03:33'
updated_date: '2026-11-29 23:51'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 254000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-242.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `check` names a `.ravdo-changelog.json` entry whose file is missing from the project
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
Approved 2026-11-29 (batch 8 of 12, wave 4): claude sonnet medium. After RV-252 (changelog_check.py). A leftover entry fails the check, like a stale one (CIR-0163).

Launched rv257: provider claude, model sonnet, effort medium.

Human accepted CDR-0014 as built 2026-11-29 (interactive); review-debt cleared.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A new acceptance record step in check names an entry whose file is missing, whatever the changelog settings. CIR-0181, CDR-0014 (proposed; review-debt). Follow-up RV-277 (P3).
<!-- SECTION:FINAL_SUMMARY:END -->
