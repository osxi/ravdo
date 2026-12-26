---
id: RV-408
title: '[EN-018] The repo''s Node pin has the current security fixes'
status: Done
assignee:
  - '@coordinator'
created_date: '2026-12-26T14:46:00Z'
updated_date: '2026-12-26T16:20:30Z'
field_updated_at:
  status: '2026-12-26T16:20:30.361Z'
  assignee: '2026-12-26T14:56:21.900Z'
  content: '2026-12-26T16:20:27.687Z'
labels:
  - P1
  - size-S
  - lane-core
milestone: m-3
dependencies: []
references:
  - https://nodejs.org/en/blog/release/v22.24.0
priority: high
type: chore
ordinal: 405000
workflow_history:
  - at: '2026-12-26T14:46:00Z'
    status: To Do
  - at: '2026-12-26T14:56:21Z'
    from: To Do
    status: In Progress
  - at: '2026-12-26T15:09:56Z'
    checked: {ac: [1]}
  - at: '2026-12-26T16:20:27Z'
    checked: {ac: [2], dod: [1, 2, 3, 4, 5]}
  - at: '2026-12-26T16:20:30Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. Reported by a bot and passed on by the human on 2026-12-26. `.tool-versions` pins Node 22.23.4. Node's release list marks two later 22.x versions as security releases: 22.23.5 (2026-11-11) and 22.24.0 (2026-12-07). To land before v0.7.0 (RV-403).

Preventive maintenance: ravdo's core is Python and uses Node only to run Backlog.md. No ravdo-specific vulnerability has been shown, and nothing points to an incident. Check for a newer 22.x security release when doing it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `.tool-versions` pins Node 22.24.0 or a later 22.x security release
- [x] #2 `check --full` passes locally on the new version, and hosted CI is green on Linux and macOS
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
Approved by the human on 2026-12-26 (batch 19), done by the coordinator.

Merged and pushed as 3d3fc35. check --full green (tests 339 s of 420). Hosted run 51965123448: both Linux jobs green, macOS waiting for a machine. The suite limits went to 180/420 s in the same commit (the human, 2026-12-26).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
.tool-versions pins Node 22.24.0, the newest 22.x security release on 2026-12-26. Done by the coordinator, commit 3d3fc35, with the suite limits raised to 180/420 s on the human's word. Local check --full green; hosted CI green on Linux and macOS for 39a46b5, which contains it (earlier macOS jobs got no machine or were superseded). No CIR, no follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
