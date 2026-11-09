---
id: RV-72
title: '[INS-007] Managed blocks and worker files follow [project] agents'
status: Done
assignee:
  - '@rv72'
created_date: '2026-10-31 04:16'
updated_date: '2026-11-09 04:04'
labels:
  - P2
  - size-M
  - lane-install
milestone: m-3
dependencies: []
priority: medium
type: feature
ordinal: 70000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-3: agents is recorded in ravdo.toml but does not yet change what is installed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 init with --agents codex writes no Claude-only files, and --agents claude writes no Codex-only files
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
Wave 2 (2026-11-08): claude sonnet high, launched without HERDR_WS.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged. Install, upgrade and worker launch follow [project] agents; codex-only installs get no Claude files and the reverse. See CIR-0052.
<!-- SECTION:FINAL_SUMMARY:END -->
