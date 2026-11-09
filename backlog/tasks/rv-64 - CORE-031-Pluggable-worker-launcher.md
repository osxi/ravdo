---
id: RV-64
title: '[CORE-031] Pluggable worker launcher'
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
ordinal: 64000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 launcher gap: isolate workspace, worktree, permissions, agent launch and contract delivery behind ADR-0007 after acceptance. Bundle Herdr and document BYO launchers for plain git worktrees and tmux without changing policy decisions.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Herdr and synthetic plain-git/tmux launchers pass the same launch-result and failure conformance; contract and permission delivery are preserved, and doctor reports the selected launcher.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: codex gpt-6.1-sol effort high (wave 3, 2026-11-02)

Implemented ADR-0007 launcher profile via optional [worker] launcher (Herdr default), bundled Herdr executable, host launch delegation, selected-launcher doctor reporting, reusable worker conformance and BYO Git/tmux documentation. Herdr and independent synthetic Git/tmux adapters pass the same nine checks. Captured RED then GREEN for selection, conformance and failed startup-read propagation. Full tests: test_worker, test_launcher, test_doctor_backends, test_adapter, test_dispatch, test_install and test_config: 7 modules (full, 4 jobs) in 34.7s: OK. Final fast gate and limitations are in reports/rv-64-handoff.md. Worker monitor selection remains RV-65. Left In Progress for coordinator review.
<!-- SECTION:NOTES:END -->
