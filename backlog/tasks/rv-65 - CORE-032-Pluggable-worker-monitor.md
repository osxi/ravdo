---
id: RV-65
title: '[CORE-032] Pluggable worker monitor'
status: Done
assignee:
  - '@codex'
created_date: '2026-10-31 02:43'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-59
priority: high
type: feature
ordinal: 65000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 monitor gap: separate Herdr status probing from core readiness policy under ADR-0007 after acceptance. Support BYO plain-git/tmux monitoring while preserving handoff marker, clean-worktree, commit-count, idle and gone semantics.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Bundled Herdr and synthetic plain-git/tmux monitors pass shared status/event tests; readiness still requires the handoff marker, commits and clean worktree, and doctor reports the selected monitor.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: codex gpt-6.1-sol effort high (wave 3, 2026-11-02)

Implemented selectable worker monitors under ADR-0007: optional [worker] monitor defaults to Herdr; worker watch retains core Git/handoff readiness and event policy. Shared conformance gates Herdr plus synthetic Git/tmux probes; doctor reports selection without calls. Full monitor, worker, launcher and doctor-backend suites passed. Git probe failures now fail visibly instead of allowing false cleanliness. Worker handoff: reports/rv-65-handoff.md; coordinator retains completion and integration gates.
<!-- SECTION:NOTES:END -->
