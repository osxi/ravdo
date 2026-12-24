---
id: RV-396
title: '[INS-041] A pin with a commit needs a named source'
status: In Progress
assignee:
  - '@rv396'
created_date: '2026-12-24T15:19:45Z'
updated_date: '2026-12-24T15:57:22Z'
field_updated_at:
  status: '2026-12-24T15:57:22.164Z'
  assignee: '2026-12-24T15:57:22.164Z'
  content: '2026-12-24T15:57:22.164Z'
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
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: security. A pin with a commit needs a named source.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A pin with a commit needs a named source
- [ ] #2 An existing project whose pin has a commit gets a message that says how to go on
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
Launched rv396: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
