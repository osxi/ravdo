---
id: RV-414
title: '[CORE-119] Several coordinators with a separate workflow repository'
status: Done
assignee:
  - '@rv414'
created_date: '2026-12-26T14:55:49Z'
updated_date: '2026-12-26T18:51:41Z'
field_updated_at:
  status: '2026-12-26T18:51:41.225Z'
  assignee: '2026-12-26T17:51:24.094Z'
  labels: '2026-12-26T18:51:40.348Z'
  content: '2026-12-26T18:51:40.349Z'
labels:
  - P2
  - size-M
  - lane-core
  - review-debt
milestone: m-11
dependencies:
  - RV-412
  - RV-413
priority: medium
type: feature
ordinal: 411000
workflow_history:
  - at: '2026-12-26T14:55:49Z'
    status: To Do
  - at: '2026-12-26T17:51:24Z'
    from: To Do
    status: In Progress
  - at: '2026-12-26T18:51:40Z'
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
  - at: '2026-12-26T18:51:41Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The setting also works when the workflow lives in its own repository.

## Why (user value)
Why: user. Part of RV-401. There the claim, board and records go to another repository than the code, so a push can be refused in either.

## Scope
Sync, claim push and renumbering in the workflow repository; code first, then the workflow, as today; going on from the finish record after a refused workflow push, without a pull by hand.

## Out of scope
Changing what the code repository may show (ADR-0009).

## Verification
Failing tests first, with two clones of both repositories.

## Decisions
The human, 2026-12-26: an opt-in `[policy]` key, off by default; the clone that pushes second renumbers its own unpushed ids and their references, pushed ids never change; both layouts (workflow in the same repository or a separate one); the key is refused on the sqlite board and when `push_after_integrate` is false. The design record of the first slice (RV-401 A) fixes names and interfaces; read it first. CDR-0049 (nothing lands unchecked), ADR-0009, ADR-0010.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Two clones that finish at the same time both land in the code repository and in the workflow repository
- [x] #2 A refused workflow push is merged and pushed again by the same run or by running finish again
- [x] #3 No task id, title or branch name reaches the code repository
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
Approved by the human on 2026-12-26 (batch 19, all waves, Claude only). Slice RV-401 F: claude opus medium. Records that follow the answers in the task land as accepted; anything beyond them is proposed with review-debt.

Launched rv414: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
With shared_main and a separate workflow repository, launch claims on the workflow's remote, worker commit pushes there, and finish lands the code first and then merges, renumbers and pushes the board; a late workflow push is merged by the same run or the next one. The code repository shows no task id, title or branch. Merge 5430ffa; check --full green (396s). Live in two clones of both repositories with Backlog.md 2.0.5 and a real check --full (launcher faked): claim, refused second claim, clash and finish OK. CDR-0059 proposed, hence review-debt. Follow-up RV-416. No CIR.
<!-- SECTION:FINAL_SUMMARY:END -->
