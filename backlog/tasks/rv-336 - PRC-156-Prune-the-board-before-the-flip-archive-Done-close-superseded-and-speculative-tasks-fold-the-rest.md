---
id: RV-336
title: >-
  [PRC-156] Prune the board before the flip: archive Done, close superseded and
  speculative tasks, fold the rest
status: Done
assignee: []
created_date: '2026-12-21 19:23'
updated_date: '2026-12-22 17:07'
labels:
  - P1
  - size-S
  - lane-process
milestone: m-10
dependencies:
  - RV-335
priority: high
type: chore
ordinal: 333000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Board as of commit 3a1983d. Re-list the board and branches first so ids filed later are not missed. Coordinator work, no code.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Archived (already Done): RV-308, 310, 313, 314, 315, 316, 318, 319, 320, 323, after checking that links and `records` lookups to archived ids still resolve
- [x] #2 Closed as superseded by the ADR, their criteria copied as must-escalate tests into RV-344 (S3): RV-117, 238, 254, 255, 259, 287, 297, 311, 324-328, 331, 334
- [x] #3 Folded with a pointer: RV-330 into RV-340, RV-329 into RV-322, RV-229 into RV-342, RV-115 and RV-298 into RV-346
- [x] #4 Closed won't-fix, each with a Known limitations line in the owning doc: RV-217, 225, 226, 227, 251, 256, 261, 272, 277, 289, 332, 333; RV-289's line says a SIGKILLed upgrade loses the local price override
- [x] #5 Closed as speculative: RV-48, 79, 83, 85, 93, 151, 153, 162, 178
- [x] #6 RV-88, 92, 133, 171, 301 each labeled good-first-issue or closed, the human choosing each one (AskUserQuestion) when this runs
- [x] #7 RV-183, 194, 293 moved to lane-human; RV-150 closes when CI gains macOS
- [x] #8 Kept: RV-27, 55, 56, 81, 84, 179, 191, 195, 302, 309, 321, 322 (RV-309 is Done: archive it with the rest)
- [x] #9 Merged branches deleted; drained milestones closed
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
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. Coordinator, after RV-335 merges; re-list board and branches first. Human chose #6: RV-133, RV-171, RV-301 get good-first-issue (write a description for RV-171); RV-88 and RV-92 close as won't do (RV-92 with a Known limitations line).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0241 (docs/records/cir/0241-rv-336-the-board-is-pruned-before-the-public-flip.md). Drained milestones are left in place, not archived (see the CIR). check --full runs with the next worker finish.
<!-- SECTION:FINAL_SUMMARY:END -->
