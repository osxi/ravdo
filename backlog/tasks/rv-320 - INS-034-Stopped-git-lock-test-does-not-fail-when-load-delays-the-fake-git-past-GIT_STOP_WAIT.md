---
id: RV-320
title: >-
  [INS-034] Stopped-git lock test does not fail when load delays the fake git
  past GIT_STOP_WAIT
status: Done
assignee:
  - '@rv320'
created_date: '2026-12-21 02:10'
updated_date: '2026-12-21 18:41'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 317000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-304.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 the stopped-git lock test passes when the fake git's trap is delayed past GIT_STOP_WAIT, or the wait is shown long enough under the CI load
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): settings lane W4, codex gpt-6.1-sol medium.

Launched rv320: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0235 (docs/records/cir/0235-rv-320-the-stopped-git-lock-test-does-not-fail-when-load-delays-the-fake-git.md). No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
