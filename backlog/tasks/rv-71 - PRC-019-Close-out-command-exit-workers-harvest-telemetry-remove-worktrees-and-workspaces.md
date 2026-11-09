---
id: RV-71
title: >-
  [PRC-019] Close-out command: exit workers, harvest telemetry, remove worktrees
  and workspaces
status: Done
assignee:
  - '@rv71'
created_date: '2026-10-31 03:31'
updated_date: '2026-11-09 03:58'
labels:
  - P2
  - size-M
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: feature
ordinal: 69000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found 2026-10-30: after integrating 12 slices the coordinator left 12 finished worker workspaces and worktrees open, and telemetry unharvested, because close-out (integration.md step 12) is only prose and no command does it. The source workflow had the same manual step; ravdo's automation goal (RV-51) says it should be a command. Branch deletion stays opt-in and needs the human's yes.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A ravdo command (e.g. worker close N) exits the agent so it writes its cost totals, runs telemetry harvest for the task, removes the worktree and closes the workspace, and refuses when the branch is unmerged or the worktree is dirty
- [ ] #2 Deleting the merged branch is a flag the human enables, off by default
- [ ] #3 integration.md step 12 names the command, and RV-51's audit lists close-out as automated
- [ ] #4 Closing a workspace that has linked worktrees passes the group flag (herdr workspace close --group) instead of failing with workspace_group_close_required
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
RV-25 scratch run 2026-10-31: herdr workspace close refused until --group was given.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0038. Merged with check --full green.
<!-- SECTION:FINAL_SUMMARY:END -->
