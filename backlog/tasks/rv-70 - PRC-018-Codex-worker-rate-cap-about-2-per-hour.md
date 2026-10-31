---
id: RV-70
title: '[PRC-018] Codex worker rate cap: about 2 per hour'
status: To Do
assignee: []
created_date: '2026-10-31 02:45'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
ordinal: 60000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Human rule 2026-10-30: limit Codex workers to about 2 started per hour, because a 5-hour usage limit fell below 50% with 4 running. Today max_codex only caps concurrency (set back to 2 tonight); it does not cap the start rate.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ravdo.toml [policy] has a Codex starts-per-hour setting (default 2) and worker launch refuses a Codex start over it, naming when the next slot opens
- [ ] #2 delegation.md Codex workers section states the cap and what to do instead (Claude worker, or wait)
<!-- AC:END -->
