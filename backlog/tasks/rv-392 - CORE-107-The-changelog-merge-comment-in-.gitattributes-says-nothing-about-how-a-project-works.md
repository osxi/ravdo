---
id: RV-392
title: >-
  [CORE-107] The changelog merge comment in .gitattributes says nothing about
  how a project works
status: Done
assignee:
  - '@rv392'
created_date: '2026-12-24T03:19:31Z'
updated_date: '2026-12-24T12:39:20Z'
field_updated_at:
  status: '2026-12-24T12:39:20.894Z'
  assignee: '2026-12-24T03:38:46.188Z'
  content: '2026-12-24T12:39:20.894Z'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-11
dependencies: []
priority: medium
type: chore
ordinal: 389000
workflow_history:
  - at: '2026-12-24T03:19:31Z'
    status: To Do
  - at: '2026-12-24T03:38:46Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T12:39:20Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The block that ravdo writes in `.gitattributes` has a neutral comment.

## Why (user value)
Why: security. In a project with a separate workflow repository (ADR-0009) this file stays public, and its comment, "Parallel slices each add a changelog entry", hints at how the project is run. Found in the final run of RV-368.

## Scope
The comment in the block, for example "Keep both sides when branches edit the changelog." `upgrade` refreshes the block in installed projects.

## Out of scope
Removing the block or `CREDITS.md`: the human accepted both on 2026-12-23.

## Verification
A test reads every file that a linked `init` leaves in the code repository.

## Decisions
ADR-0009, update of 2026-12-23.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The block's comment names neither slices nor parallel work, in new installs and after upgrade
- [x] #2 A test fails when a file that init --workflow leaves in the code repository, the framework command excepted, names the board, records, telemetry, ravdo.toml, slices or workers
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
Added to batch 16 by the human 2026-12-23 as a Codex slice: provider codex, model gpt-6.1-sol, effort medium. The coordinator commits the diff after reading it; merging and pushing wait for the human's yes on the diff summary (delegation.md, Outside diffs).

Human, 2026-12-23: the coordinator may merge and push this Codex slice without showing the diff first, provided it has read the whole diff, found nothing unexpected, and check --full is green. Anything unexpected still goes to the human.

Launched rv392: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: the managed .gitattributes comment uses neutral wording; upgrade refreshes the old one and keeps the rule. A test reads every file that a linked project tracks for workflow terms. Merge 7f2f5dc. Checked: the coordinator read the whole Codex diff and committed it on top of v0.5.0; check --full green. No CIR needed. Reachable: init and upgrade.
<!-- SECTION:FINAL_SUMMARY:END -->
