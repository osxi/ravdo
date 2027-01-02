---
id: RV-440
title: '[INS-046] Release v0.8.0'
status: In Progress
assignee:
  - '@coordinator'
created_date: '2027-01-02T00:47:24Z'
updated_date: '2027-01-02T00:47:26Z'
field_updated_at:
  status: '2027-01-02T00:47:26.101Z'
  assignee: '2027-01-02T00:47:26.101Z'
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
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: security. Every release up to v0.7.0 starts Codex workers in Herdr with -a on-request, so Codex's own reviewer can let a command out of the sandbox unseen (RV-425). Users get the fix only with a release, and with it the worker sandbox on macOS, Backlog.md 2.1.0 and gdtoolkit 4.8.0.

Steps: CONTRIBUTING.md, Releasing. The release commit stays local until the go, because README then names a tag that does not exist yet.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The human gave the go for the tag, the release notes and the advisory
- [ ] #2 Hosted CI is green on Linux and macOS for the release commit
- [ ] #3 From the public tag, with an empty cache each: a default install, a second clone of it, an install with committed files, an upgrade of a pinned and of a committed project
- [ ] #4 The security advisory is published with the release, or the human decided against it
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
