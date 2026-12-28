---
id: RV-420
title: >-
  [CORE-123] An outdated browser board is reported after the Backlog.md pin
  changes
status: To Do
assignee: []
created_date: '2026-12-27T23:19:01Z'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-11
dependencies: []
priority: medium
type: bug
ordinal: 417000
workflow_history:
  - at: '2026-12-27T23:19:02Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A person who has the browser board open learns that it runs an older Backlog.md than the project pins.

## Why (user value)
`ravdo backlog browser` runs until it is stopped, and a changed pin does not reach it. On 2026-12-27 a 1.53.0 server started on 2026-12-16 was still serving this board after the pin moved to 2.0.5 (544a678). Its cards showed "NaNy ago" on 81 tasks: the 1.53.0 card adds `:00Z` to a date that 2.x already writes with seconds and `Z`. The task files are correct. An old server can also edit files that the newer version has upgraded; what it would write was not tested.

## Scope
Find a browser board that serves this project with another version than the pin, and say so with the port and how to restart it. The server answers `/api/version` and `/api/config` (project name) on localhost. Decide in the plan where it is said (`doctor`, `ready`, or before a board command) and how the port is found (`default_port` may be taken by another project). Add to the upgrade notes that an open browser board must be restarted.

## Out of scope
Stopping or restarting the server: it is the person's process. Changing dates in task files. The version bump itself.

## Verification
Failing test first, with a synthetic local HTTP server that reports an older version, the pinned version, another project, and no answer.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A browser board that serves this project with another version than the pin is reported with its version, the pinned version, its port and how to restart it
- [ ] #2 Nothing is reported for a current server, another project's server, or no server, and no command fails or waits noticeably because of the check
- [ ] #3 The upgrade notes say to restart an open browser board
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
