---
id: RV-33
title: '[PRC-007] Worker close-out helper: ravdo worker finish'
status: To Do
assignee: []
created_date: '2026-10-30 21:14'
labels:
  - P2
  - size-M
  - lane-process
milestone: m-4
dependencies:
  - RV-8
  - RV-11
ordinal: 33000
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The source workflow's integration is a manual checklist. Script the mechanical parts so the experience is the same with fewer slips: after the coordinator's review, check for unmerged paths, merge --no-ff, format, check --full, record telemetry outcomes, exit the worker, harvest, remove worktree, branch and workspace, and print what is left to the human or coordinator (reachability, CIR, follow-ups, Done). Never pushes unless policy.push_after_integrate is true. Stops on any failure without cleaning up.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ravdo worker finish <ID> runs the steps in the documented order and stops at the first failure
- [ ] #2 It harvests before removing the worktree and never pushes when policy says no
- [ ] #3 Tests with a fake herdr and a temp repo cover success, conflict and failed-check paths
<!-- AC:END -->
