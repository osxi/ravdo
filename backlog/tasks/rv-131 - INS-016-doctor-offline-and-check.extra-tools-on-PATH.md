---
id: RV-131
title: '[INS-016] doctor --offline and check.extra tools on PATH'
status: In Progress
assignee:
  - '@rv131'
created_date: '2026-11-09 04:09'
updated_date: '2026-11-25 02:28'
labels:
  - P3
  - size-S
  - lane-install
milestone: m-3
dependencies:
  - RV-5
priority: low
type: feature
ordinal: 128000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-5: the newer-release check can wait up to 10s offline, and doctor does not check [check.extra] commands.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 doctor --offline makes no network call and prints the same output minus the newer-release line
- [ ] #2 A missing check.extra tool prints missing check.extra.<name> and does not fail doctor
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
Launched rv131: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
