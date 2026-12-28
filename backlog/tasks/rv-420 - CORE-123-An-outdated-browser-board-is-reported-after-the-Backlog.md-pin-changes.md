---
id: RV-420
title: >-
  [CORE-123] An outdated browser board is reported after the Backlog.md pin
  changes
status: Done
assignee:
  - '@rv420'
created_date: '2026-12-27T23:19:01Z'
updated_date: '2026-12-28T16:15:50Z'
field_updated_at:
  status: '2026-12-28T16:15:50.393Z'
  assignee: '2026-12-28T15:42:31.115Z'
  content: '2026-12-28T16:15:50.393Z'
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
  - at: '2026-12-28T15:42:31Z'
    from: To Do
    status: In Progress
  - at: '2026-12-28T16:15:50Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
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
- [x] #1 A browser board that serves this project with another version than the pin is reported with its version, the pinned version, its port and how to restart it
- [x] #2 Nothing is reported for a current server, another project's server, or no server, and no command fails or waits noticeably because of the check
- [x] #3 The upgrade notes say to restart an open browser board
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Only for the backlog-md backend. Read /api/version and /api/config on 127.0.0.1; report only when projectName is this project's board name and the version differs from [board] backlog_version. Silent for no server, another project, a current version, a timeout, bad JSON or any other error.
2. Short timeout, no proxy from the environment, no redirects. Establish how the port is found when default_port is taken or --port was given; do not scan widely. What cannot be found is a Known limitations line.
3. One helper used by doctor and ready. The port and the fetch can be passed in, so most tests need no socket; also tests with a real synthetic HTTP server on a free port. No test may touch port 6420: a person's board may be there.
4. Message: running version, pinned version, port, how to restart it. ravdo never stops the server.
5. Check whether the Backlog.md entry under Unreleased in the changelog already meets criterion 3; add the new behavior there without repeating it.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Human 2026-12-28: say it in `doctor` and in plain `ready` (the full message, not only the advisory count), as advice that never changes an exit code. Approved: one Codex worker, gpt-6.1-sol, medium. The human also approved pushing this task's Codex work once the coordinator has read the whole diff and check --full passes.

Launched rv420: provider codex, model gpt-6.1-sol, effort medium.

Coordinator: read the whole diff before running it. Ran the real-server tests outside the sandbox: 13 pass. Against real servers: 2.0.5 and 1.53.0 are reported, by doctor too; the live 2.1.0 board is not; at most about 2 ms. The CDR candidate (default_port and the next two ports) is dismissed: plugins.md states it.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
doctor and plain ready say when a browser board of this project runs another Backlog.md than the pin, with both versions, the port and how to restart. They look at default_port and the next two ports on 127.0.0.1; a board on another port is not found (Known limitations in plugins.md). Exit codes do not change. Built by a Codex worker (gpt-6.1-sol, medium), first pass. check --full passed on the merged result (152 s). Users reach it with a plain ready or doctor, from the next release. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
