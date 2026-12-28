---
id: RV-361
title: '[PRC-162] Spelling: project words and excluded paths'
status: Done
assignee:
  - '@rv361'
created_date: '2026-12-23T17:09:00Z'
updated_date: '2026-12-28T15:21:21Z'
field_updated_at:
  status: '2026-12-23T20:27:49.218Z'
  assignee: '2026-12-23T19:53:26.557Z'
  content: '2026-12-28T15:21:21.388Z'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-11
dependencies: []
priority: low
type: feature
ordinal: 358000
workflow_history:
  - at: '2026-12-23T19:53:26Z'
    from: To Do
    status: In Progress
  - at: '2026-12-23T20:27:49Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the first migration of an existing project to ravdo v0.3.1 (RV-27).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 [spelling] accepts extra words and path excludes, and the bundled list covers grey and artefact
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
spelling.words adds project words and spelling.exclude skips paths; the bundled list has the two missing words and their forms. Merge b9bdc43; full check and CI green. Not verified: the migrated project itself.
<!-- SECTION:FINAL_SUMMARY:END -->
