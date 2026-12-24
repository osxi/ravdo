---
id: RV-396
title: '[INS-041] A pin with a commit needs a named source'
status: Done
assignee:
  - '@rv396'
created_date: '2026-12-24T15:19:45Z'
updated_date: '2026-12-24T17:16:23Z'
field_updated_at:
  status: '2026-12-24T16:29:05.768Z'
  assignee: '2026-12-24T15:57:22.164Z'
  content: '2026-12-24T17:16:23.881Z'
labels:
  - P1
  - size-S
  - lane-install
milestone: m-3
dependencies:
  - RV-395
priority: high
type: bug
ordinal: 393000
workflow_history:
  - at: '2026-12-24T15:19:45Z'
    status: To Do
  - at: '2026-12-24T15:57:22Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T16:29:05Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: security. A pin with a commit needs a named source.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A pin with a commit needs a named source
- [x] #2 An existing project whose pin has a commit gets a message that says how to go on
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
Launched rv396: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A framework pin that names a commit runs, and is written, only when the clone or CI names its source; otherwise the message says how to move the pin to a release or name the source. The fetch, check and doctor name the commit, and the guide says how to review a changed pin. check --full green at the merge. A pinned project gets it when its pin moves to v0.5.1.

Reason, second fix and release notes: CIR-0263.
<!-- SECTION:FINAL_SUMMARY:END -->
