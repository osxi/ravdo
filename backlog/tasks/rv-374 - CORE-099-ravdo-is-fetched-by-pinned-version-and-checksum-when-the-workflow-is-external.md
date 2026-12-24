---
id: RV-374
title: >-
  [CORE-099] ravdo is fetched by pinned version and checksum when the workflow
  is external
status: Done
assignee:
  - '@rv374'
created_date: '2026-12-23T23:55:39Z'
updated_date: '2026-12-24T03:15:57Z'
field_updated_at:
  status: '2026-12-24T03:15:57.012Z'
  assignee: '2026-12-24T02:32:19.424Z'
  content: '2026-12-24T03:15:57.012Z'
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
  - at: '2026-12-24T03:15:57Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Last slice of RV-368; design in ADR-0009 (point 8). Tests use a local source, no network.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The code repository tracks only the launcher, the pin and an ignore file under .ravdo/, and a checksum mismatch refuses to run
- [x] #2 Setup works from the public releases, a mirror or a private repository with the existing Git login, locally and in CI, and fails clearly without access
- [x] #3 The network is needed once per version: a second checkout and a sandboxed worker run from the cache
- [x] #4 Paths under .ravdo/ that the instructions and project scripts use work in every worktree
- [x] #5 upgrade changes the pin and runs migrations against the workflow repository
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv374: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: with a separate workflow repository the code repository tracks only the command, an ignore file and pin.json in .ravdo/; the pinned release is fetched with git once per version, checked and cached. Merge c2bddfe. Checked: check --full green (279s); by the coordinator in scratch projects: a source without the version refused with nothing changed, a changed release refused before any of it ran, an edited file refused, a second clone ran from the cache, a live sandboxed worker used the board and .ravdo/docs, and a round trip restored every file. Hosted CI: both Linux jobs passed, macOS not waited for. Not verified: an SSH source, a real CI job. Both CDR candidates accepted by the human as CDR-0046. No CIR needed. Reachable: ravdo init --workflow, ravdo workflow external; the guide.
<!-- SECTION:FINAL_SUMMARY:END -->
