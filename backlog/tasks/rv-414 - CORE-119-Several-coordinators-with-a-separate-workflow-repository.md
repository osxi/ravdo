---
id: RV-414
title: '[CORE-119] Several coordinators with a separate workflow repository'
status: In Progress
assignee:
  - '@rv414'
created_date: '2026-12-26T14:55:49Z'
updated_date: '2026-12-26T17:51:24Z'
field_updated_at:
  content: '2026-12-26T17:51:24.094Z'
  status: '2026-12-26T17:51:24.094Z'
  assignee: '2026-12-26T17:51:24.094Z'
labels:
  - P2
  - size-M
  - lane-core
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
- [ ] #1 Two clones that finish at the same time both land in the code repository and in the workflow repository
- [ ] #2 A refused workflow push is merged and pushed again by the same run or by running finish again
- [ ] #3 No task id, title or branch name reaches the code repository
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
Approved by the human on 2026-12-26 (batch 19, all waves, Claude only). Slice RV-401 F: claude opus medium. Records that follow the answers in the task land as accepted; anything beyond them is proposed with review-debt.

Launched rv414: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
