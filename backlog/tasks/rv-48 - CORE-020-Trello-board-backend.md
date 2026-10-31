---
id: RV-48
title: '[CORE-020] Trello board backend'
status: To Do
assignee: []
created_date: '2026-10-31 00:47'
updated_date: '2026-10-31 00:47'
labels:
  - P2
  - size-L
  - lane-core
milestone: m-9
dependencies:
  - RV-29
ordinal: 48000
priority: medium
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
