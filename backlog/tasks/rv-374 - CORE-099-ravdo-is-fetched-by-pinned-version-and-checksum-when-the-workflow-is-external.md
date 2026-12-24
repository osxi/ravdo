---
id: RV-374
title: >-
  [CORE-099] ravdo is fetched by pinned version and checksum when the workflow
  is external
status: In Progress
assignee:
  - '@rv374'
created_date: '2026-12-23T23:55:39Z'
updated_date: '2026-12-24T02:32:19Z'
field_updated_at:
  status: '2026-12-24T02:32:19.424Z'
  assignee: '2026-12-24T02:32:19.424Z'
  content: '2026-12-24T02:32:19.424Z'
labels:
  - P2
  - size-L
  - lane-install
milestone: m-11
dependencies:
  - RV-372
  - RV-373
priority: medium
type: feature
ordinal: 371000
workflow_history:
  - at: '2026-12-23T23:55:40Z'
    status: To Do
  - at: '2026-12-24T02:32:19Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Last slice of RV-368; design in ADR-0009 (point 8). Tests use a local source, no network.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The code repository tracks only the launcher, the pin and an ignore file under .ravdo/, and a checksum mismatch refuses to run
- [ ] #2 Setup works from the public releases, a mirror or a private repository with the existing Git login, locally and in CI, and fails clearly without access
- [ ] #3 The network is needed once per version: a second checkout and a sandboxed worker run from the cache
- [ ] #4 Paths under .ravdo/ that the instructions and project scripts use work in every worktree
- [ ] #5 upgrade changes the pin and runs migrations against the workflow repository
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv374: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->
