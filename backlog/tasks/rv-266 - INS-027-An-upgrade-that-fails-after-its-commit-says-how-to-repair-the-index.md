---
id: RV-266
title: '[INS-027] An upgrade that fails after its commit says how to repair the index'
status: Done
assignee:
  - '@rv266'
created_date: '2026-11-29 04:14'
updated_date: '2026-11-29 20:44'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 263000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-247.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 when updating the index after the upgrade or `--sync-agents` commit fails, git status shows no staged change to the committed paths, or upgrade names the command that fixes it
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
Approved 2026-11-29 (batch 8 of 12, wave 2): codex gpt-6.1-sol medium. After RV-267 (upgrade/install). Reuse install.index_repair (RV-247) where it fits.

Launched rv266: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
When the index update after an upgrade or --sync-agents commit fails, upgrade keeps the commit and names the command that repairs the index. CIR-0176. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
