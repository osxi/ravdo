---
id: RV-357
title: '[PRE-053] A plain prettier format script leaves ravdo''s files alone'
status: Done
assignee:
  - '@rv357'
created_date: '2026-12-23T17:09:00Z'
updated_date: '2026-12-23T21:25:03Z'
field_updated_at:
  status: '2026-12-23T21:25:03.017Z'
  assignee: '2026-12-23T19:58:24.354Z'
  content: '2026-12-23T21:25:03.017Z'
labels:
  - P3
milestone: m-11
dependencies: []
priority: low
type: feature
ordinal: 354000
workflow_history:
  - at: '2026-12-23T19:58:24Z'
    from: To Do
    status: In Progress
  - at: '2026-12-23T21:25:03Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-353.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 in a new node project whose format script is `prettier --write .`, `.ravdo/ravdo format` changes no file under `.ravdo/`
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv357: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The node helper leaves ravdo's files out of a plain prettier script (CDR-0040). Merge be80c67; full check and CI green, and tried with real npm and Prettier 3. Not verified: real pnpm, yarn or bun.
<!-- SECTION:FINAL_SUMMARY:END -->
