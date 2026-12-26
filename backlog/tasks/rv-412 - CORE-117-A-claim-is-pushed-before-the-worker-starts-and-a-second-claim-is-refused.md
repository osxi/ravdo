---
id: RV-412
title: >-
  [CORE-117] A claim is pushed before the worker starts, and a second claim is
  refused
status: Done
assignee:
  - '@rv412'
created_date: '2026-12-26T14:55:47Z'
updated_date: '2026-12-26T17:51:11Z'
field_updated_at:
  status: '2026-12-26T17:25:59.858Z'
  assignee: '2026-12-26T16:38:41.452Z'
  content: '2026-12-26T17:51:11.830Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-11
dependencies:
  - RV-410
priority: medium
type: feature
ordinal: 409000
workflow_history:
  - at: '2026-12-26T14:55:47Z'
    status: To Do
  - at: '2026-12-26T16:38:41Z'
    from: To Do
    status: In Progress
  - at: '2026-12-26T17:25:58Z'
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
  - at: '2026-12-26T17:25:59Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Two clones that claim one task end with one owner.

## Why (user value)
Why: user. Part of RV-401. Today the claim is a local commit made after the worker started, so two machines can build the same task.

## Scope
With the setting on, `worker launch` syncs, claims, and pushes the claim before the agent starts; `worker resume` accepts a task that this clone claimed. What happens to a pushed claim when the start fails follows the ADR.

## Out of scope
Worker limits across machines: they stay per machine.

## Verification
Failing tests first, with the two-clone fixture and a fake launcher.

## Decisions
The human, 2026-12-26: an opt-in `[policy]` key, off by default; the clone that pushes second renumbers its own unpushed ids and their references, pushed ids never change; both layouts (workflow in the same repository or a separate one); the key is refused on the sqlite board and when `push_after_integrate` is false. The design record of the first slice (RV-401 A) fixes names and interfaces; read it first. CDR-0049 (nothing lands unchecked), ADR-0009, ADR-0010.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Of two clones that claim the same task at once, one worker starts; the other launch stops before it creates anything and names the owner
- [x] #2 A start that fails after the claim was pushed can be resumed from the same clone, or released with a printed command
- [x] #3 Only the claim and already committed board or records work is pushed; unpushed code commits stop the launch with a message
- [x] #4 With the setting off, launch makes the same git calls as before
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
Approved by the human on 2026-12-26 (batch 19, all waves, Claude only). Slice RV-401 D: claude opus medium. Records that follow the answers in the task land as accepted; anything beyond them is proposed with review-debt.

Launched rv412: provider claude, model opus, effort medium.

Coordinator, live with Backlog.md 2.0.5 in two throwaway clones (launcher faked): the claim is made in the temporary worktree and pushed, and the second clone is refused with the owner named.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
With shared_main on, worker launch claims on top of the fetched remote, pushes the claim and only then starts the worker; a second clone stops before it creates anything and names the claim commit and its author. A failed start can be resumed from the same clone or released with the printed line; worker commit pushes too. With the setting off the git calls equal a recording from before the change. Merge 85b1cea; check --full green. Not verified yet: the real Backlog.md claiming in the temporary worktree and a real worker with the setting on (RV-415). A separate workflow repository is RV-414. No CIR, no follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
