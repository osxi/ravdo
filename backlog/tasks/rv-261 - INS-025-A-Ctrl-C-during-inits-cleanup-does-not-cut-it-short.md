---
id: RV-261
title: '[INS-025] A Ctrl-C during init''s cleanup does not cut it short'
status: Done
assignee: []
created_date: '2026-11-29 03:44'
updated_date: '2026-12-22 17:06'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 258000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-246.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a Ctrl-C sent while a failed or stopped init is removing its files leaves no `.ravdo/` or `ravdo.toml` it created
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Pruned 2026-12-22 in RV-336 (plan approved by the human). Won't fix: recorded as a line under Known limitations in README.md.
<!-- SECTION:FINAL_SUMMARY:END -->
