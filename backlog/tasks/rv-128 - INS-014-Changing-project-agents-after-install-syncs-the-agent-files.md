---
id: RV-128
title: '[INS-014] Changing [project] agents after install syncs the agent files'
status: Done
assignee:
  - '@rv128'
created_date: '2026-11-09 04:03'
updated_date: '2026-11-12 02:55'
labels:
  - P2
  - size-S
  - lane-install
milestone: m-3
dependencies:
  - RV-72
priority: medium
type: feature
ordinal: 125000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-72: install and upgrade follow [project] agents, but editing agents later changes nothing until a new version is upgraded to, and a codex-only project keeps an existing CLAUDE.md with a stale ravdo block.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 After editing [project] agents, one documented command adds the selected agents' files and removes the unselected ones
- [x] #2 A CLAUDE.md in a project without claude has its ravdo block removed or kept by a documented rule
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
upgrade --sync-agents re-syncs agent files; CLAUDE.md block dropped for non-claude projects. CIR-0061.
<!-- SECTION:FINAL_SUMMARY:END -->
