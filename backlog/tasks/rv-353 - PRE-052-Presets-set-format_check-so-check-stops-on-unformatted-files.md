---
id: RV-353
title: '[PRE-052] Presets set format_check so check stops on unformatted files'
status: Done
assignee:
  - '@rv353'
created_date: '2026-12-23 00:06'
updated_date: '2026-12-23 17:09'
labels:
  - P3
milestone: m-11
dependencies: []
priority: low
type: feature
ordinal: 350000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-338.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a fresh project of each preset with a formatter fails `check` on an unformatted file before `test` runs
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv353: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0256
<!-- SECTION:FINAL_SUMMARY:END -->
