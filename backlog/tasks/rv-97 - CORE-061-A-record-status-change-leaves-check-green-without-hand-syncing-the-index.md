---
id: RV-97
title: >-
  [CORE-061] A record status change leaves check green without hand-syncing the
  index
status: Done
assignee:
  - '@codex'
created_date: '2026-11-01 15:56'
updated_date: '2026-11-04 22:15'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-3
dependencies: []
priority: medium
type: bug
ordinal: 95000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 scratch run (2026-10-31).

After accepting ADR-0001 by editing its status, check failed with 'docs/records/README.md is stale (run records sync)'. Every worker then ran records sync and touched an out-of-scope file in its slice; the two edits only merged cleanly because they were identical. Make the accept path update the index (a records accept command or a documented single step) and keep workers from needing it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Changing a record's status through the documented path leaves records check clean
- [x] #2 decisions.md describes that one step
- [x] #3 A test covers accepting a proposed record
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
Added records sync --check as the documented coordinator finalization step after editing both status fields. Regression tests cover accepting proposed ADRs/CDRs, other terminal statuses, invalid status edits, and custom-store projections. No records-store protocol change; coordinator retains Done and full integration gate.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0031. Merged with check --full green.
<!-- SECTION:FINAL_SUMMARY:END -->
