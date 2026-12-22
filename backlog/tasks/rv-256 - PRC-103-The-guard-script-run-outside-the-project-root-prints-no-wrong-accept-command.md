---
id: RV-256
title: >-
  [PRC-103] The guard script run outside the project root prints no wrong accept
  command
status: Done
assignee: []
created_date: '2026-11-29 03:33'
updated_date: '2026-12-22 17:06'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 253000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-242.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 for a job that changes directory before `changelog_check.py`, the failure hint never names a command that refuses the file or accepts a different one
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
Pruned 2026-12-22 in RV-336 (plan approved by the human). Won't fix: recorded as a line under Known limitations in framework/docs/process/checks.md.
<!-- SECTION:FINAL_SUMMARY:END -->
