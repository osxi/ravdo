---
id: RV-181
title: '[PRC-066] followups checks types against the board''s configured list'
status: Done
assignee:
  - '@rv181'
created_date: '2026-11-26 04:34'
updated_date: '2026-11-26 19:41'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 178000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-165.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 on a board whose type list differs from the six documented types, one unconfigured type files nothing and a configured custom type is accepted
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
Approved 2026-11-26 (batch of 12, wave 3): codex gpt-6.1-sol medium.

Launched rv181: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0120 (Codex gpt-6.1-sol medium). followups preflights every type against the board's list (new optional board verb 'types'; backlog-md reads config get types) and files nothing on a miss; backends without it keep the six defaults. Reachable via ravdo followups. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
