---
id: RV-217
title: '[INS-022] Init refuses any answer that is not valid UTF-8 before writing'
status: Done
assignee: []
created_date: '2026-11-27 22:59'
updated_date: '2026-12-22 17:06'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 214000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-202.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `init --name` with a non-UTF-8 byte exits 1 and writes nothing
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
