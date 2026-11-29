---
id: RV-243
title: '[PRC-093] A stale acceptance does not stay usable'
status: Done
assignee:
  - '@rv243'
created_date: '2026-11-29 01:04'
updated_date: '2026-11-29 02:53'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 240000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-228.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 after a section matches its tag again, its old record entry is reported or removed, so the old correction cannot return unnoticed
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
Approved 2026-11-28 (batch 7 of 12, wave 2): claude sonnet medium. After RV-240 (changelog guard).

Launched rv243: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
An old acceptance entry for a section that matches its tag again now fails the changelog guard. CIR-0163. Follow-ups RV-252, RV-253. CDR candidate dismissed (fail-closed precedent).
<!-- SECTION:FINAL_SUMMARY:END -->
