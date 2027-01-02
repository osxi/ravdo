---
id: RV-440
title: '[INS-046] Release v0.8.0'
status: Done
assignee:
  - '@coordinator'
created_date: '2027-01-02T00:47:24Z'
updated_date: '2027-01-02T01:33:30Z'
field_updated_at:
  status: '2027-01-02T01:33:30.376Z'
  assignee: '2027-01-02T00:47:26.101Z'
  content: '2027-01-02T01:33:30.376Z'
labels:
  - P1
  - size-S
  - lane-install
  - lane-human
milestone: m-3
dependencies: []
references:
  - CONTRIBUTING.md
priority: high
type: chore
ordinal: 437000
workflow_history:
  - at: '2027-01-02T00:47:25Z'
    status: To Do
  - at: '2027-01-02T00:47:26Z'
    from: To Do
    status: In Progress
  - at: '2027-01-02T01:33:30Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: security. Every release up to v0.7.0 starts Codex workers in Herdr with -a on-request, so Codex's own reviewer can let a command out of the sandbox unseen (RV-425). Users get the fix only with a release, and with it the worker sandbox on macOS, Backlog.md 2.1.0 and gdtoolkit 4.8.0.

Steps: CONTRIBUTING.md, Releasing. The release commit stays local until the go, because README then names a tag that does not exist yet.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The human gave the go for the tag, the release notes and the advisory
- [x] #2 Hosted CI is green on Linux and macOS for the release commit
- [x] #3 From the public tag, with an empty cache each: a default install, a second clone of it, an install with committed files, an upgrade of a pinned and of a committed project
- [x] #4 The security advisory is published with the release, or the human decided against it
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
v0.8.0 is released from d02bf48: check --full green (321 s), hosted CI green on Linux and macOS (run 53225892858; the macOS job needed a rerun, GitHub had no machine at first). From the public tag, each with an empty cache: a default install, a second clone of it, an install with committed files, and upgrades from v0.7.0 of a pinned and of a committed project, all with doctor clean and check passing. The human gave the go for the release and for the advisory on 2027-01-01: GHSA-w7qq-8mvm-xm69, high, every release up to 0.7.0. Done by the coordinator, so there was no handoff to read. The next changelog entry adds a new Unreleased heading. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
