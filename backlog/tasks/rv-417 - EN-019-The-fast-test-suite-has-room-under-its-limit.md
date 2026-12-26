---
id: RV-417
title: '[EN-019] The fast test suite has room under its limit'
status: In Progress
assignee:
  - '@coordinator'
created_date: '2026-12-26T20:42:38Z'
updated_date: '2026-12-26T20:42:51Z'
field_updated_at:
  status: '2026-12-26T20:42:51.877Z'
  assignee: '2026-12-26T20:42:51.877Z'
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
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: contributor. The fast suite takes 173 to 181 s of its 180 s limit, so a check fails now and then although every test passes. The human, 2026-12-26: make it faster, drop no test, keep the limit at 180 s; before v0.7.0. Scope: speed up the slowest modules (shared templates, fewer repeated installs) or mark slow tests support.slow so that they run with --full only; the full suite stays inside 420 s.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The fast suite takes at most 150 s on this machine with nothing else running, measured twice
- [ ] #2 No test or assertion is dropped: the full suite runs as many tests as before, and stays inside 420 s
- [ ] #3 What moved to the full suite is listed in the Final Summary, and each area it covers keeps a fast test
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
