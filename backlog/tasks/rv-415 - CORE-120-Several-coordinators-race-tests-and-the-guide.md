---
id: RV-415
title: '[CORE-120] Several coordinators: race tests and the guide'
status: Done
assignee:
  - '@rv415'
created_date: '2026-12-26T14:55:50Z'
updated_date: '2026-12-26T19:54:21Z'
field_updated_at:
  status: '2026-12-26T19:54:21.978Z'
  assignee: '2026-12-26T18:51:59.498Z'
  content: '2026-12-26T19:54:21.101Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-11
dependencies:
  - RV-414
priority: medium
type: feature
ordinal: 412000
workflow_history:
  - at: '2026-12-26T14:55:50Z'
    status: To Do
  - at: '2026-12-26T18:51:59Z'
    from: To Do
    status: In Progress
  - at: '2026-12-26T19:54:21Z'
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
  - at: '2026-12-26T19:54:21Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A person can set up a second coordinator from the guide, and the whole flow is proven.

## Why (user value)
Why: user. Part of RV-401. The parts were tested one by one.

## Scope
Race tests in the full suite only (two clones that launch, create and finish at the same moment, in both layouts); the guide, delegation.md, integration.md; known limitations (limits are per machine, telemetry is not shared, merging stays the bottleneck, old commit messages keep an old id).

## Out of scope
New behavior.

## Verification
The full suite stays inside its limit. The coordinator also tries it with real workers in two throwaway clones.

## Decisions
The human, 2026-12-26: an opt-in `[policy]` key, off by default; the clone that pushes second renumbers its own unpushed ids and their references, pushed ids never change; both layouts (workflow in the same repository or a separate one); the key is refused on the sqlite board and when `push_after_integrate` is false. The design record of the first slice (RV-401 A) fixes names and interfaces; read it first. CDR-0049 (nothing lands unchecked), ADR-0009, ADR-0010.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A full-suite test runs two clones that finish at the same moment: both slices land and each landed commit passed the full check
- [x] #2 A full-suite test runs two clones that create tasks and records and claim one task at the same moment: no id is shared and the task has one owner
- [x] #3 The guide says how to turn the setting on, what is refused and what a second machine does not share
- [x] #4 The changelog names the key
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
Approved by the human on 2026-12-26 (batch 19, all waves, Claude only). Slice RV-401 G: claude opus medium. Records that follow the answers in the task land as accepted; anything beyond them is proposed with review-debt.

Launched rv415: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Two coordinators race as separate processes with pushes forced to collide, in both layouts; what the remotes hold is asserted. The races found two bugs, both fixed: a push refused while the remote still stored another one counted as final, and two clones in one parent folder could remove each other's .ravdo-worktrees. The guide has 'Several coordinators', from a fresh clone. Merge 9fe51c3; check --full green (403s); hosted CI green. Live trial by the coordinator in two throwaway clones with a real install, Backlog.md 2.0.5 and real headless Claude workers, one repository: one owner for a contested task, both simultaneous finishes landed, clashing ids renumbered. No CDR, CIR or follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
