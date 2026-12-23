---
id: RV-349
title: '[PRC-161] Run one live Codex worker under the forbid-only rules'
status: Done
assignee:
  - '@rv349'
created_date: '2026-12-22 16:36'
updated_date: '2026-12-23 15:33'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-11
dependencies: []
priority: medium
type: spike
ordinal: 346000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-340.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a handoff records that `format`, `check --jobs 4` and `test` ran to completion in the sandbox, or names the job that needs a sandbox exception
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
Launched rv349: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Tests pass in the Codex sandbox; format, format_check and lint need a writable uv tool directory. Record: docs/records/cir/0253-rv-349-a-live-codex-worker-runs-the-tests-in-the-sandbox-but-not-uvx-ruff.md
<!-- SECTION:FINAL_SUMMARY:END -->
