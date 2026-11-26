---
id: RV-116
title: '[PRC-028] Replace hand-written approval-pane fixtures with captured real panes'
status: Done
assignee:
  - '@rv116'
created_date: '2026-11-04 22:28'
updated_date: '2026-11-26 00:40'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: chore
ordinal: 114000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-104 fixtures are written from remembered Claude and Codex prompt text. Whether a bare digit or y/p/esc submits without Enter is unconfirmed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Fixtures come from scrubbed real panes and a live worker approve answered one real prompt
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
Approved 2026-11-25: coordinator runs this live trial on the batch's real workers (RV-116 panes scrubbed and leak-scanned before commit; RV-135 on the RV-134 or RV-161 Codex worker).

2026-11-25 batch: no worker hit an approval prompt in 15 launches (no BLOCKED event), so no real pane was captured. Left open; needs a run that deliberately triggers a prompt.

Launched rv116: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Real Claude pane captured from a staged trial; worker approve now parses it, waits before the deny message, and answered live prompts (--once key 1; --deny key 4). AC #1 met for Claude; Codex panes and a live deny with the wait fix move to RV-170. CIR-0101. Follow-ups RV-167 to RV-170.
<!-- SECTION:FINAL_SUMMARY:END -->
