---
id: RV-188
title: '[PRC-068] Guard against a same-line Unreleased heading edit silently merging'
status: In Progress
assignee:
  - '@rv188'
created_date: '2026-11-26 18:43'
updated_date: '2026-11-27 03:49'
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
- [ ] #1 a release branch that renames `## Unreleased` while a slice adds an entry fails `check` (or the release procedure) instead of producing two headings
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-26 (batch of 12, wave 3): claude sonnet high. Human: the guard is a check job that fails when the changelog has more than one '## Unreleased' heading.

Launched rv188: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
