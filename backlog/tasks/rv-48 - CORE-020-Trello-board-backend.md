---
id: RV-48
title: '[CORE-020] Trello board backend'
status: Done
assignee: []
created_date: '2026-10-31 00:47'
updated_date: '2026-12-22 17:06'
labels:
  - P2
  - size-L
  - lane-core
milestone: m-9
dependencies:
  - RV-29
priority: medium
type: feature
ordinal: 48000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Use a Trello board as the ravdo board, as the first hosted-tracker backend.

## Scope
Plugin `ravdo-board-trello` (stdlib urllib) mapping lists to statuses, cards to tasks, labels, checklists to acceptance criteria. Credentials only through environment variables, never written to the repo. Capabilities declare what Trello cannot do (for example atomic create), and the core degrades or warns. Offline tests use a recorded fake server.

## Verification
Conformance suite against the fake server; a manual HU task for the real service.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Passes the conformance suite against a fake Trello server
- [ ] #2 No token is ever logged or written to disk by ravdo
- [ ] #3 A human-check task exists for trying it against a real board
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Pruned 2026-12-22 in RV-336 (plan approved by the human). Won't do: speculative, no user has asked for it. Reopen with a real use.
<!-- SECTION:FINAL_SUMMARY:END -->
