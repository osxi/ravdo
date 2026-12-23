---
id: RV-195
title: '[PRE-024] The fast test of an rspec Rails app leaves out system specs'
status: In Progress
assignee:
  - '@rv195'
created_date: '2026-11-26 20:11'
updated_date: '2026-12-23 18:31'
labels:
  - P3
  - size-S
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 192000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-182.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 in an rspec Rails project `ravdo test` does not run `spec/system` and `ravdo test --full` does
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
Launched rv195: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
