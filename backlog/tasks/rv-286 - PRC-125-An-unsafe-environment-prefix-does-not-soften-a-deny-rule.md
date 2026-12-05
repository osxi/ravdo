---
id: RV-286
title: '[PRC-125] An unsafe environment prefix does not soften a deny rule'
status: Done
assignee:
  - '@rv286'
created_date: '2026-11-30 00:52'
updated_date: '2026-12-05 19:08'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 283000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-282.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `GIT_DIR=x git push` is denied, so `--once` is refused for it (today it escalates and `--once` is accepted; unchanged by this slice)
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 2, approvals lane after RV-283: claude sonnet high. Escalate rather than hard-deny; no line newly allowed. Cap differential runs at 4000 lines with a timeout.

Launched rv286: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A deny rule wins over an unsafe environment name: GIT_DIR=x git push is denied and --once refused. CIR-0191. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
