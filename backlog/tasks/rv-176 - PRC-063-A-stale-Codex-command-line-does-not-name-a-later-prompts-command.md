---
id: RV-176
title: '[PRC-063] A stale Codex command line does not name a later prompt''s command'
status: Done
assignee:
  - '@rv176'
created_date: '2026-11-26 03:49'
updated_date: '2026-11-26 20:47'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 173000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a pane with an old `$` command line above a live non-command prompt parses with no command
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
Approved 2026-11-26 (batch of 12, wave 4): claude sonnet medium. Runs after RV-175 (same approvals.py).

Launched rv176: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0126. A Codex $ line is the command only when blank lines alone separate it from the options; a wrapped Codex command now escalates (never answered yes). Synthetic panes only; RV-170 verifies on real Codex. Follow-up RV-199.
<!-- SECTION:FINAL_SUMMARY:END -->
