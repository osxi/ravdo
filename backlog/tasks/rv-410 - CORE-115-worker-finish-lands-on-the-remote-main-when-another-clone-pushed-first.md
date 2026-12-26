---
id: RV-410
title: >-
  [CORE-115] worker finish lands on the remote main when another clone pushed
  first
status: In Progress
assignee:
  - '@rv410'
created_date: '2026-12-26T14:55:45Z'
updated_date: '2026-12-26T15:21:56Z'
field_updated_at:
  content: '2026-12-26T15:21:56.788Z'
  status: '2026-12-26T15:21:56.788Z'
  assignee: '2026-12-26T15:21:56.788Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-11
dependencies:
  - RV-409
priority: medium
type: feature
ordinal: 407000
workflow_history:
  - at: '2026-12-26T14:55:45Z'
    status: To Do
  - at: '2026-12-26T15:21:56Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
With the setting on, `worker finish` lands on the remote main even when another clone landed meanwhile.

## Why (user value)
Why: user. Part of RV-401. Today finish never fetches. It closes the worker out before the push, so a refused push comes when the worktree is gone and only a linked project has a record to go on from.

## Scope
Fetch and bring in the remote base branch before the merge and check; on a refused push fetch, merge again and check again under the rules of CDR-0049; a bounded number of tries; a stopped run can be run again. Board and records commits on the local base branch that are not pushed yet are kept.

## Out of scope
Claims, id renumbering, the push of a separate workflow repository.

## Verification
Failing tests first, with the two-clone fixture and a stub check. Never force-push.

## Decisions
The human, 2026-12-26: an opt-in `[policy]` key, off by default; the clone that pushes second renumbers its own unpushed ids and their references, pushed ids never change; both layouts (workflow in the same repository or a separate one); the key is refused on the sqlite board and when `push_after_integrate` is false. The design record of the first slice (RV-401 A) fixes names and interfaces; read it first. CDR-0049 (nothing lands unchecked), ADR-0009, ADR-0010.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 When the remote main moved before or during finish, the slice lands on it, and every landed commit that differs in more than board or records files has passed the full check
- [ ] #2 A refused push never leaves the slice half closed: running finish again completes it, and no force-push is ever made
- [ ] #3 Without a reachable remote, finish stops before it changes anything and says so
- [ ] #4 With the setting off, finish runs the same git commands as before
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
Approved by the human on 2026-12-26 (batch 19, all waves, Claude only). Slice RV-401 B: claude opus high. Records that follow the answers in the task land as accepted; anything beyond them is proposed with review-debt.

Launched rv410: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->
