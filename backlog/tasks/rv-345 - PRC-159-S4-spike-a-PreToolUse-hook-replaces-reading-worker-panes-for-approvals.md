---
id: RV-345
title: >-
  [PRC-159] S4 spike: a PreToolUse hook replaces reading worker panes for
  approvals
status: To Do
assignee: []
created_date: '2026-12-21 19:23'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-11
dependencies:
  - RV-343
priority: low
type: spike
ordinal: 342000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A decided and recorded answer: can a PreToolUse hook replace pane reading for Claude workers (and what Codex offers), with a prototype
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
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).
<!-- SECTION:NOTES:END -->
