---
id: RV-319
title: >-
  [PRC-145] Worker approve allows an allowed command whose comment holds an
  apostrophe
status: In Progress
assignee:
  - '@rv319'
created_date: '2026-12-21 01:59'
updated_date: '2026-12-21 18:24'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 316000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-239.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with default rules, `git status # don't` is allowed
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): approvals lane W4, claude sonnet high.

Launched rv319: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
