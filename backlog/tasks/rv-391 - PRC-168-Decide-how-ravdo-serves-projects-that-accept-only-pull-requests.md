---
id: RV-391
title: '[PRC-168] Decide how ravdo serves projects that accept only pull requests'
status: Done
assignee: []
created_date: '2026-12-24T03:15:27Z'
updated_date: '2026-12-24T14:03:24Z'
field_updated_at:
  labels: '2026-12-24T14:03:04.060Z'
  content: '2026-12-24T14:03:24.876Z'
  status: '2026-12-24T14:03:24.876Z'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-11
dependencies:
  - RV-381
priority: medium
type: spike
ordinal: 388000
workflow_history:
  - at: '2026-12-24T03:15:28Z'
    status: To Do
  - at: '2026-12-24T14:03:04Z'
    checked: {ac: [1, 2]}
  - at: '2026-12-24T14:03:24Z'
    from: To Do
    status: Done
    checked: {dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
An ADR says whether and how `worker finish` works when the main branch accepts only pull requests.

## Why (user value)
Why: user. `finish` only merges locally and pushes, so a project whose main branch is protected cannot use it. The human put that user in scope on 2026-12-23. There is no evidence of demand yet, so this is a decision and not a feature.

## Scope
Write the ADR with the human. It covers at least: who opens the pull request and with which login, whether `check --full` runs before it, who merges, when the task is closed out, and what a linked project's pull request may say (ADR-0009 point 7). Build on the order that PRC-166 settles.

## Out of scope
Implementing it: slices are filed after the ADR is accepted.

## Verification
The human accepts or declines the ADR.

## Decisions
ADR-0009; the CDR from PRC-166.

## Open questions
- [x] Which shape? Answered by the human 2026-12-24: stay with local merges and document the limit (ADR-0010).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 An ADR is accepted or declined by the human, with the options that were weighed
- [x] #2 If it is accepted, the implementation slices are filed with criteria
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
ADR-0010, accepted by the human on 2026-12-24: ravdo merges locally and does not open pull requests. The README and the guide state the limit. No slices are filed; a request from a user reopens it. No worker, so no handoff. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
