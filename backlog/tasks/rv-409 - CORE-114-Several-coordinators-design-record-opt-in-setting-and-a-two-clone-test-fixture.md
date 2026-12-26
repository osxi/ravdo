---
id: RV-409
title: >-
  [CORE-114] Several coordinators: design record, opt-in setting and a two-clone
  test fixture
status: To Do
assignee: []
created_date: '2026-12-26T14:55:44Z'
updated_date: '2026-12-26T14:55:51Z'
field_updated_at:
  content: '2026-12-26T14:55:51.708Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-11
dependencies: []
priority: medium
type: feature
ordinal: 406000
workflow_history:
  - at: '2026-12-26T14:55:44Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The design for two coordinators on one main is written down, and a project can turn the setting on.

## Why (user value)
Why: user. Part of RV-401. Later slices share interfaces, so these are fixed first.

## Scope
The ADR: sync order in finish, claim order, id renumbering, resume after a refused push, both layouts. The `[policy]` key with its declaration, validation and doctor line. A test helper that makes a bare remote and two clones.

## Out of scope
Any fetch, push or renumbering.

## Verification
Tests for the key: default off, wrong type, refused on sqlite and without `push_after_integrate`.

## Decisions
The human, 2026-12-26: an opt-in `[policy]` key, off by default; the clone that pushes second renumbers its own unpushed ids and their references, pushed ids never change; both layouts (workflow in the same repository or a separate one); the key is refused on the sqlite board and when `push_after_integrate` is false. The design record of the first slice (RV-401 A) fixes names and interfaces; read it first. CDR-0049 (nothing lands unchecked), ADR-0009, ADR-0010.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The ADR names the key, the order of fetch, merge, check and push, the claim order, which ids may change, and how a stopped run is resumed, for both layouts
- [ ] #2 The key is off by default; on the sqlite board, or with push_after_integrate false, launch and finish refuse with one line that says why, and doctor reports it
- [ ] #3 A test helper gives a bare remote and two clones that later tests use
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
Approved by the human on 2026-12-26 (batch 19, all waves, Claude only). Slice RV-401 A: coordinator. Records that follow the answers in the task land as accepted; anything beyond them is proposed with review-debt.
<!-- SECTION:NOTES:END -->
