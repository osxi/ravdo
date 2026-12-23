---
id: RV-27
title: '[INS-005] Adopt ravdo in its first consuming project'
status: Done
assignee: []
created_date: '2026-10-30 03:22'
updated_date: '2026-12-23 17:40'
labels:
  - P1
  - size-L
  - lane-install
milestone: m-1
dependencies: []
priority: high
type: chore
ordinal: 27000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Replace the process tooling baked into the project ravdo was extracted from with an installed ravdo, so both share one framework and improvements flow both ways.

## Why (user value)
Proves that ravdo can take over a real, mature project without losing anything, and ends the duplicated copy of the process.

## Scope
Install into the existing repo (INS-001) with the matching stack preset; move the generic rules into the managed blocks and keep project rules in the project section; hand the board, records, privacy scan, spelling and budget checks over to ravdo; keep stack-specific tools (test sharding, screenshots, export, generators) project-side and wire them in as check jobs; keep existing records, tasks and ids as they are; keep local telemetry history local. Retire the old worker scripts only once their ravdo replacements (PRC-002) and telemetry (CORE-004) exist. The project-specific plan lives on that project's own board, not here.

## Out of scope
Changing the project's product code; moving any project content into ravdo.

## Verification
The project's full check gives the same result before and after; ready/records/board commands report the same tasks; a worktree and CI both run the installed framework; no project-specific text appears in the ravdo repo.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The consuming project's full check passes before and after adoption with the same set of checks
- [x] #2 Existing records, tasks and task ids are unchanged and its generic rules come from the managed blocks
- [x] #3 Stack-specific tools stay in the project and run as check jobs
- [x] #4 No project-specific content is added to the ravdo repo
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-12: claude opus high (ask-first opus-high-on-size-L). Consuming project and timing still to confirm before wave 3.

2026-11-25: deferred by the human out of the 15-slice batch; plan it in an attended session.

2026-11-25: left out of the batch of 12 again; the human drives it in the consuming project.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0257. The human did this in the consuming project; the evidence is its report. No worker or handoff here.
<!-- SECTION:FINAL_SUMMARY:END -->
