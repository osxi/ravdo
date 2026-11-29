---
id: RV-267
title: >-
  [INS-028] Upgrade without claude keeps the AGENTS.md block when CLAUDE.md is a
  symlink to it
status: Done
assignee:
  - '@rv267'
created_date: '2026-11-29 05:20'
updated_date: '2026-11-29 20:18'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 264000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-236.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 upgrade of a codex-only project whose `CLAUDE.md` is a symlink to `AGENTS.md` leaves `AGENTS.md` with its refreshed ravdo block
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
Approved 2026-11-29 (batch 8 of 12, wave 1): claude sonnet medium. upgrade.py/blocks.py: RV-266, RV-262 run after it.

Launched rv267: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Without claude, upgrade and --sync-agents leave a CLAUDE.md that is the same file as AGENTS.md alone, so the AGENTS.md block stays. CIR-0174. Follow-up RV-271 (P2).
<!-- SECTION:FINAL_SUMMARY:END -->
