---
id: RV-411
title: '[CORE-116] Record ids that clash with a pushed record are renumbered'
status: In Progress
assignee:
  - '@rv411'
created_date: '2026-12-26T14:55:46Z'
updated_date: '2026-12-26T15:22:14Z'
field_updated_at:
  content: '2026-12-26T15:22:14.707Z'
  status: '2026-12-26T15:22:14.707Z'
  assignee: '2026-12-26T15:22:14.707Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-11
dependencies:
  - RV-409
priority: medium
type: feature
ordinal: 408000
workflow_history:
  - at: '2026-12-26T14:55:46Z'
    status: To Do
  - at: '2026-12-26T15:22:14Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A record made in two clones under one number ends with two numbers, and nothing points to the wrong one.

## Why (user value)
Why: user. Part of RV-401. Two clones that write the next CDR both take the same number, and `records check` then fails after the merge.

## Scope
One function, as the ADR names it, that compares the unpushed records with the fetched base branch, gives clashing unpushed ones the next free number and updates file name, id, title, heading, index and references in unpushed changes. The bundled markdown-files store; a store without the ability is named as such.

## Out of scope
Calling it from finish or launch (RV-401 E and G wire it up). Task ids.

## Verification
Failing tests first, with the two-clone fixture.

## Decisions
The human, 2026-12-26: an opt-in `[policy]` key, off by default; the clone that pushes second renumbers its own unpushed ids and their references, pushed ids never change; both layouts (workflow in the same repository or a separate one); the key is refused on the sqlite board and when `push_after_integrate` is false. The design record of the first slice (RV-401 A) fixes names and interfaces; read it first. CDR-0049 (nothing lands unchecked), ADR-0009, ADR-0010.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 After renumbering, records check passes and the pushed record is byte-identical
- [ ] #2 References to the renumbered record made in unpushed work follow it; references to the pushed record with the same old number do not change
- [ ] #3 A reference that cannot be attributed to one of the two is listed for the coordinator, never guessed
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
Approved by the human on 2026-12-26 (batch 19, all waves, Claude only). Slice RV-401 C: claude opus medium. Records that follow the answers in the task land as accepted; anything beyond them is proposed with review-debt.

Launched rv411: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
