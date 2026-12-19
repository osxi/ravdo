---
id: RV-273
title: >-
  [PRC-114] A malformed heading of a tagged release is reported without a record
  entry
status: In Progress
assignee:
  - '@rv273'
created_date: '2026-11-29 21:28'
updated_date: '2026-12-19 22:45'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 270000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-252.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with a tagged `## 0.2.0` under `## Unreleased` changed to `##0.2.0` and no record entry, check fails and names the line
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
Approved by the human 2026-12-12 (interactive) as batch 10, wave 4, changelog lane: codex gpt-6.1-sol medium.

Launched rv273: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
