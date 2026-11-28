---
id: RV-214
title: '[EN-010] Codex workers can run the pinned ruff through the uv cache'
status: In Progress
assignee:
  - '@rv214'
created_date: '2026-11-27 04:38'
updated_date: '2026-11-28 17:41'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-4
dependencies: []
priority: medium
type: chore
ordinal: 211000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-201: uvx needs to write ~/.cache/uv (lock), which a Codex sandbox may not allow.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 In a launched Codex worker, .ravdo/ravdo lint exits zero with no manual approval
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-27 (batch of 12, wave 4): codex gpt-6.1-sol medium. Human: in-repo fix only (UV_CACHE_DIR at an ignored folder inside the worktree); do not change ~/.codex config. The slice itself is the live Codex proof.

2026-11-28 human: wave 4 runs in the next session (batch approval of 2026-11-27 still holds; the gate is cleared).

Launched rv214: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
