---
id: RV-70
title: '[PRC-018] Codex worker rate cap: about 2 per hour'
status: Done
assignee:
  - '@rv69'
created_date: '2026-10-31 02:45'
updated_date: '2026-11-12 02:43'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: feature
ordinal: 60000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Human rule 2026-10-30: limit Codex workers to about 2 started per hour, because a 5-hour usage limit fell below 50% with 4 running. Today max_codex only caps concurrency (set back to 2 tonight); it does not cap the start rate.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ravdo.toml [policy] has a Codex starts-per-hour setting (default 2) and worker launch refuses a Codex start over it, naming when the next slot opens
- [x] #2 delegation.md Codex workers section states the cap and what to do instead (Claude worker, or wait)
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
policy.codex_starts_per_hour (default 2); launch refuses over the cap and names the next slot. CIR-0058. Follow-up RV-136.
<!-- SECTION:FINAL_SUMMARY:END -->
