---
id: RV-415
title: '[CORE-120] Several coordinators: race tests and the guide'
status: In Progress
assignee:
  - '@rv415'
created_date: '2026-12-26T14:55:50Z'
updated_date: '2026-12-26T18:51:59Z'
field_updated_at:
  content: '2026-12-26T18:51:59.498Z'
  status: '2026-12-26T18:51:59.498Z'
  assignee: '2026-12-26T18:51:59.498Z'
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
- [ ] #1 A full-suite test runs two clones that finish at the same moment: both slices land and each landed commit passed the full check
- [ ] #2 A full-suite test runs two clones that create tasks and records and claim one task at the same moment: no id is shared and the task has one owner
- [ ] #3 The guide says how to turn the setting on, what is refused and what a second machine does not share
- [ ] #4 The changelog names the key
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
Approved by the human on 2026-12-26 (batch 19, all waves, Claude only). Slice RV-401 G: claude opus medium. Records that follow the answers in the task land as accepted; anything beyond them is proposed with review-debt.

Launched rv415: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
