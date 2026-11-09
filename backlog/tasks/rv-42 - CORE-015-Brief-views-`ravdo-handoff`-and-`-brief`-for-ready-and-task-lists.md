---
id: RV-42
title: '[CORE-015] Brief views: `ravdo handoff` and `--brief` for ready and task lists'
status: Done
assignee:
  - '@claude'
created_date: '2026-10-31 00:46'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-8
dependencies:
  - RV-28
priority: high
type: feature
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
- [x] #1 handoff prints the five sections and warns on a missing or non-final HANDOFF COMPLETE
- [x] #2 ready --brief and the task list view print one line per task
- [x] #3 worker-contract.md names the handoff section headings the digest relies on
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: claude sonnet, default effort (wave 2026-10-30)
<!-- SECTION:NOTES:END -->
