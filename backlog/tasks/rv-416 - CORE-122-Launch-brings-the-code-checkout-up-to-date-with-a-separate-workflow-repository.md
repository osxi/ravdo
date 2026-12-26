---
id: RV-416
title: >-
  [CORE-122] Launch brings the code checkout up to date with a separate workflow
  repository
status: To Do
assignee: []
created_date: '2026-12-26T18:51:24Z'
updated_date: '2026-12-26T20:42:38Z'
field_updated_at:
  content: '2026-12-26T20:42:38.149Z'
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
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-414.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with `shared_main` and a separate workflow repository, `worker launch` starts the worker on the newest commit of the code's remote base branch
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
Filed from RV-414; NOT approved to start. ADR-0012 point 5 says that launch syncs; with a separate workflow repository it syncs the board only. Until this is done, pull in the code checkout first (integration.md, Known limitations).

Approved by the human on 2026-12-26 to be in v0.7.0: claude opus medium.
<!-- SECTION:NOTES:END -->
