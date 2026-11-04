---
id: RV-97
title: >-
  [CORE-061] A record status change leaves check green without hand-syncing the
  index
status: In Progress
assignee:
  - '@rv97'
created_date: '2026-11-01 15:56'
updated_date: '2026-11-04 22:10'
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
- [ ] #1 Changing a record's status through the documented path leaves records check clean
- [ ] #2 decisions.md describes that one step
- [ ] #3 A test covers accepting a proposed record
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
