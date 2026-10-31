---
id: RV-65
title: '[CORE-032] Pluggable worker monitor'
status: To Do
assignee: []
created_date: '2026-10-31 02:43'
updated_date: '2026-10-31 02:44'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-59
ordinal: 65000
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 monitor gap: separate Herdr status probing from core readiness policy under ADR-0007 after acceptance. Support BYO plain-git/tmux monitoring while preserving handoff marker, clean-worktree, commit-count, idle and gone semantics.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Bundled Herdr and synthetic plain-git/tmux monitors pass shared status/event tests; readiness still requires the handoff marker, commits and clean worktree, and doctor reports the selected monitor.
<!-- AC:END -->
