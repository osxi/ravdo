---
id: RV-214
title: '[EN-010] Codex workers can run the pinned ruff through the uv cache'
status: Done
assignee:
  - '@rv214'
created_date: '2026-11-27 04:38'
updated_date: '2026-11-28 18:13'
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
- [x] #1 In a launched Codex worker, .ravdo/ravdo lint exits zero with no manual approval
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
Approved 2026-11-27 (batch of 12, wave 4): codex gpt-6.1-sol medium. Human: in-repo fix only (UV_CACHE_DIR at an ignored folder inside the worktree); do not change ~/.codex config. The slice itself is the live Codex proof.

2026-11-28 human: wave 4 runs in the next session (batch approval of 2026-11-27 still holds; the gate is cleared).

Launched rv214: provider codex, model gpt-6.1-sol, effort medium.

Integrated 2026-11-28: check --full green (127s), first pass. Live Codex lint exited zero without approval. CIR-0149. Follow-up RV-235 (CORE-083, renumbered from the worker's CORE-081).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Setup, format and lint run the pinned ruff with UV_CACHE_DIR=.uv-cache, an ignored per-worktree cache that sandboxed Codex workers can write. CIR-0149. Follow-up RV-235 (doctor probes the tool behind env).
<!-- SECTION:FINAL_SUMMARY:END -->
