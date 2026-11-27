---
id: RV-188
title: '[PRC-068] Guard against a same-line Unreleased heading edit silently merging'
status: Done
assignee:
  - '@rv188'
created_date: '2026-11-26 18:43'
updated_date: '2026-11-27 04:17'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 185000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-180.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a release branch that renames `## Unreleased` while a slice adds an entry fails `check` (or the release procedure) instead of producing two headings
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
Approved 2026-11-26 (batch of 12, wave 3): claude sonnet high. Human: the guard is a check job that fails when the changelog has more than one '## Unreleased' heading.

Launched rv188: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0134. A repo check job fails on a second ## Unreleased heading, one not first, or a ## heading with no blank line above, which together catch both merge orders. Follow-ups RV-211, RV-212, RV-213.
<!-- SECTION:FINAL_SUMMARY:END -->
