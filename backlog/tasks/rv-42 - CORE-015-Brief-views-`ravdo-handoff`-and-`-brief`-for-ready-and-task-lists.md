---
id: RV-42
title: '[CORE-015] Brief views: `ravdo handoff` and `--brief` for ready and task lists'
status: To Do
assignee: []
created_date: '2026-10-31 00:46'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-8
dependencies:
  - RV-28
ordinal: 42000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Give the coordinator only the part of a handoff or list it needs.

## Scope
`ravdo handoff <file>` prints changes, the exact check line, not-verified, deviations and follow-ups, and flags a missing HANDOFF COMPLETE. `--brief` on `ready` and task listings prints one line per task (id, title, labels). Reads through the board interface, not Backlog.md files.

## Verification
Tests on sample handoffs, including malformed ones.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 handoff prints the five sections and warns on a missing or non-final HANDOFF COMPLETE
- [ ] #2 ready --brief and the task list view print one line per task
- [ ] #3 worker-contract.md names the handoff section headings the digest relies on
<!-- AC:END -->
