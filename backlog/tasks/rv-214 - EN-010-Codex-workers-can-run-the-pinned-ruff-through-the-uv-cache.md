---
id: RV-214
title: '[EN-010] Codex workers can run the pinned ruff through the uv cache'
status: To Do
assignee: []
created_date: '2026-11-27 04:38'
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
