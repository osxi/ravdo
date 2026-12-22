---
id: RV-289
title: >-
  [INS-032] The ignored local price override is lost when an upgrade is
  SIGKILLed
status: Done
assignee: []
created_date: '2026-12-06 03:20'
updated_date: '2026-12-22 17:06'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 286000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-274.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 after SIGKILL during upgrade, the restore path brings back `.ravdo/data/telemetry_prices.local.json`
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
