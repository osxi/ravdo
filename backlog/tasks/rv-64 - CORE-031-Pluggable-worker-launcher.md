---
id: RV-64
title: '[CORE-031] Pluggable worker launcher'
status: In Progress
assignee:
  - '@claude'
created_date: '2026-10-31 02:43'
updated_date: '2026-11-03 01:47'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-59
priority: high
ordinal: 64000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 launcher gap: isolate workspace, worktree, permissions, agent launch and contract delivery behind ADR-0007 after acceptance. Bundle Herdr and document BYO launchers for plain git worktrees and tmux without changing policy decisions.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Herdr and synthetic plain-git/tmux launchers pass the same launch-result and failure conformance; contract and permission delivery are preserved, and doctor reports the selected launcher.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: codex gpt-6.1-sol effort high (wave 3, 2026-11-02)
<!-- SECTION:NOTES:END -->
