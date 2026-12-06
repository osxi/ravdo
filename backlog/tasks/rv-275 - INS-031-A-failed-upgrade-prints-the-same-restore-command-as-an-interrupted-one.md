---
id: RV-275
title: >-
  [INS-031] A failed upgrade prints the same restore command as an interrupted
  one
status: Done
assignee:
  - '@rv275'
created_date: '2026-11-29 21:36'
updated_date: '2026-12-06 15:19'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 272000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-262.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a failed migration, file write or rejected commit before the upgrade commit prints a command that, run from any directory, leaves the files as before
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 3, install lane after RV-274: codex gpt-6.1-sol medium.

Launched rv275: provider codex, model gpt-6.1-sol, effort medium. Relaunched by hand: Codex 0.172 showed an update prompt at startup; skipped once (no update installed).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A failed upgrade before its commit prints the shared restore command (git -C root) and puts back the price override. CIR-0195. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
