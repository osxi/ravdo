---
id: RV-252
title: >-
  [PRC-099] An acceptance entry for a version the changelog no longer has is
  reported
status: Done
assignee:
  - '@rv252'
created_date: '2026-11-29 02:53'
updated_date: '2026-11-29 21:28'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 249000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-243.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with an accepted section deleted from the changelog, check names its leftover record entry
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
Approved 2026-11-29 (batch 8 of 12, wave 3): claude sonnet medium. changelog_check.py: RV-257 runs after it. A leftover entry fails the check, like a stale one (CIR-0163).

Launched rv252: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The changelog guard fails on an acceptance entry whose version has no section and names it; a hidden or malformed heading is named instead, without delete advice. CIR-0178. Follow-up RV-273 (P3).
<!-- SECTION:FINAL_SUMMARY:END -->
