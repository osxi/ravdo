---
id: RV-417
title: '[EN-019] The fast test suite has room under its limit'
status: Done
assignee:
  - '@coordinator'
created_date: '2026-12-26T20:42:38Z'
updated_date: '2026-12-26T21:31:29Z'
field_updated_at:
  status: '2026-12-26T21:31:29.729Z'
  assignee: '2026-12-26T20:42:51.877Z'
  content: '2026-12-26T21:31:28.762Z'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-1
dependencies: []
priority: high
type: chore
ordinal: 414000
workflow_history:
  - at: '2026-12-26T20:42:39Z'
    status: To Do
  - at: '2026-12-26T20:42:51Z'
    from: To Do
    status: In Progress
  - at: '2026-12-26T21:31:28Z'
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
  - at: '2026-12-26T21:31:29Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: contributor. The fast suite takes 173 to 181 s of its 180 s limit, so a check fails now and then although every test passes. The human, 2026-12-26: make it faster, drop no test, keep the limit at 180 s; before v0.7.0. Scope: speed up the slowest modules (shared templates, fewer repeated installs) or mark slow tests support.slow so that they run with --full only; the full suite stays inside 420 s.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The fast suite takes at most 150 s on this machine with nothing else running, measured twice
- [x] #2 No test or assertion is dropped: the full suite runs as many tests as before, and stays inside 420 s
- [x] #3 What moved to the full suite is listed in the Final Summary, and each area it covers keeps a fast test
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The fast suite takes 133.5 s and 141 s (two runs; was 171 to 181 s) and 446 CPU s instead of 588. 30 tests in 18 modules got support.slow and run with --full only: whole conformance runs of the bundled launcher, monitor, notifier and Backlog.md board, broken-plugin conformance runs, and end-to-end repeats in the land, two-repositories, rails, telemetry, bridge, preset, changelog and shared-finish modules. Every module keeps fast tests of its area. The diff only adds the 30 marks: no test or assertion is gone. Full suite 396 s of 420 s.
<!-- SECTION:FINAL_SUMMARY:END -->
