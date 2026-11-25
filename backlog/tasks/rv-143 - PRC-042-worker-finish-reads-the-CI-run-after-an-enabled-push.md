---
id: RV-143
title: '[PRC-042] worker finish reads the CI run after an enabled push'
status: Done
assignee:
  - '@rv143'
created_date: '2026-11-12 02:56'
updated_date: '2026-11-25 15:06'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies:
  - RV-51
priority: low
type: feature
ordinal: 140000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the RV-51 automation audit (F6), related to RV-80 (the documented post-push CI read).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 After a push, finish prints the hosted CI result for the pushed commit
- [x] #2 finish skips the CI wait when the push touches only backlog/ or docs paths (integration.md, RV-80)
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
Approved 2026-11-25 (batch of 15, wave 4): claude sonnet medium.

Launched rv143: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0096 (docs/records/cir/0096-worker-finish-reads-the-hosted-ci-run-after-its-push.md).
<!-- SECTION:FINAL_SUMMARY:END -->
