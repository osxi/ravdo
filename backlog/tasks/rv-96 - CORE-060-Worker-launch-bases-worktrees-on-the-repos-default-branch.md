---
id: RV-96
title: '[CORE-060] Worker launch bases worktrees on the repo''s default branch'
status: Done
assignee:
  - '@rv96'
created_date: '2026-11-01 15:56'
updated_date: '2026-11-09 03:59'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: medium
type: bug
ordinal: 94000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 scratch run (2026-10-31).

The launcher passes --base main. In a project whose branch is master, or anything else, launch fails with 'invalid reference: main' and nothing says why. Use [policy] or the repo's current default branch, and make init record it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Launch works in a repo whose default branch is not main
- [x] #2 worker watch uses the same base
- [x] #3 Test covers a non-main default branch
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
Claimed 2026-11-01 by coordinator. Provider/model/effort: codex/gpt-6.1-sol/medium.

RV-112 reconcile (2026-11-08): #1 merge-time full-check result was not recorded (CIR-0023); later check --full runs on main are the evidence. #3 CIR-0023 linked; #5 RV-105 filed.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged. Launch, claim reminder and watch use the repo's default branch; init records it. See CIR-0023.
<!-- SECTION:FINAL_SUMMARY:END -->

Implemented shared policy.base_branch resolution for worker launch and watch; init records the detected default. Detection is offline: origin HEAD, local main/master, then the primary worktree branch so linked worktrees keep the same fallback. RED captured for non-main launch, watch, and init. Worker full suite and install full suite passed; complete verification is in reports/rv-96-handoff.md. RV-95 launch code matched main; no rebase needed.

Verification: test --full passed 383 tests; the updated worker suite passed 27 tests, install suite passed 21 tests, privacy scan: clean. Final fast check and commit are detailed in the handoff. No follow-ups required; task remains In Progress for coordinator review.
<!-- SECTION:NOTES:END -->
