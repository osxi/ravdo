---
id: RV-271
title: >-
  [INS-029] A project with claude keeps the AGENTS.md block when CLAUDE.md is
  the same file
status: Done
assignee:
  - '@rv271'
created_date: '2026-11-29 20:18'
updated_date: '2026-12-05 18:47'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 268000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-267.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 init, upgrade and upgrade --sync-agents of a claude project whose CLAUDE.md links to AGENTS.md leave AGENTS.md with its ravdo agents block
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 1, install lane: codex gpt-6.1-sol medium.

Launched rv271: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Init and upgrade keep the AGENTS.md block when CLAUDE.md is the same file (symlink either way or hard link). CIR-0190. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
