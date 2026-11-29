---
id: RV-228
title: '[PRC-083] A deliberate edit to a released changelog section can be accepted'
status: Done
assignee:
  - '@rv228'
created_date: '2026-11-27 23:39'
updated_date: '2026-11-29 01:04'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 225000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-212.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a documented action lets one reviewed released-section correction pass check while a new late entry still fails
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
Approved 2026-11-28 (batch of 12, wave 4): claude sonnet high. After RV-224 (changelog guard). Human: a ravdo command records the reviewed section's hash in a tracked file; check passes while the section matches that hash, and a new late entry still fails.

2026-11-28 coordinator: RV-224 changed releases(): section boundaries now skip ## lines inside closed fences and comments; build the section hash on releases().

Launched rv228: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
ravdo changelog accept <version> records a reviewed section's hash in .ravdo-changelog.json; check passes while it matches. CIR-0156. Follow-ups RV-241 (P2), RV-242, RV-243.
<!-- SECTION:FINAL_SUMMARY:END -->
