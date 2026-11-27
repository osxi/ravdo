---
id: RV-202
title: '[PRC-074] Init takes the project''s changelog path'
status: Done
assignee:
  - '@rv202'
created_date: '2026-11-27 03:26'
updated_date: '2026-11-27 23:00'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 199000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-187.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ravdo init given a non-default changelog path writes [project] changelog and a union rule for that path in the install commit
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
Approved 2026-11-27 (batch of 12, wave 1): claude sonnet medium. Changelog/init chain: RV-211 and RV-212 run after it.

Launched rv202: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0139 (docs/records/cir/0139-rv-202-init-takes-the-project-s-changelog-path.md). Follow-ups: RV-216 RV-217 .
<!-- SECTION:FINAL_SUMMARY:END -->
