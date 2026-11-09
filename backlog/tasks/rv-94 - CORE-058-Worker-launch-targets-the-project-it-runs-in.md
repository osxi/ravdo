---
id: RV-94
title: '[CORE-058] Worker launch targets the project it runs in'
status: Done
assignee:
  - '@rv94'
created_date: '2026-11-01 15:56'
updated_date: '2026-11-09 03:59'
labels:
  - P1
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: high
type: bug
ordinal: 92000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 scratch run (2026-10-31).

`ravdo worker launch` takes its repository from HERDR_WS or the focused Herdr workspace and ignores the directory it runs in. Run from a scratch project with the ravdo repo's workspace focused, it created a worktree and started a worker in the ravdo repo, where the task did not exist. Related to RV-64 (pluggable launcher); fix in the herdr launcher so it holds for any adapter.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Launch refuses, naming both paths, when the workspace's repo root differs from the project root (the cwd's repo) unless an explicit override is given
- [x] #2 A test covers the mismatch and the matching case
- [x] #3 worker.py usage text says which repo is used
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

Implemented repository identity guard before Herdr worktree creation, including explicit workspace selection. Added --allow-repo-mismatch as an explicit leading override; HERDR_WS alone does not bypass validation. Linked Git worktrees match their main repository. Regression RED captured; full worker suite passes (24 tests). Usage documents repository selection and override. Handoff: reports/rv-94-handoff.md. Coordinator retains Done and integration gates.

RV-112 reconcile (2026-11-08): #1 check --full green after merge (115s, CIR-0021); #3 CIR-0021 linked; #5 RV-95, RV-96, RV-104 filed.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged. Launch refuses a workspace from another repository unless --allow-repo-mismatch. See CIR-0021.
<!-- SECTION:FINAL_SUMMARY:END -->
