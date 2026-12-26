---
id: RV-416
title: >-
  [CORE-122] Launch brings the code checkout up to date with a separate workflow
  repository
status: Done
assignee:
  - '@rv416'
created_date: '2026-12-26T18:51:24Z'
updated_date: '2026-12-26T21:17:41Z'
field_updated_at:
  status: '2026-12-26T21:17:41.954Z'
  assignee: '2026-12-26T20:43:07.089Z'
  content: '2026-12-26T21:17:41.049Z'
labels:
  - P2
milestone: m-11
dependencies: []
priority: medium
type: feature
ordinal: 413000
workflow_history:
  - at: '2026-12-26T18:51:24Z'
    status: To Do
  - at: '2026-12-26T20:43:07Z'
    from: To Do
    status: In Progress
  - at: '2026-12-26T21:17:41Z'
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
  - at: '2026-12-26T21:17:41Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-414.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with `shared_main` and a separate workflow repository, `worker launch` starts the worker on the newest commit of the code's remote base branch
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
Filed from RV-414; NOT approved to start. ADR-0012 point 5 says that launch syncs; with a separate workflow repository it syncs the board only. Until this is done, pull in the code checkout first (integration.md, Known limitations).

Approved by the human on 2026-12-26 to be in v0.7.0: claude opus medium.

Launched rv416: provider claude, model opus, effort medium.

CDR candidate (code comes in between the board fetch and the claim; resume never does) dismissed: it carries out ADR-0012 point 5 and is documented in integration.md.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
With shared_main and a separate workflow repository, worker launch fast-forwards the code checkout's base branch to its remote before it claims, so the worker starts on what other clones landed; when it cannot, it stops with one line and nothing claimed. Resume leaves the code alone. Merge e813926; check --full green. Tested with real git and a fake launcher, not with a real worker in that layout. No CIR, no follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
