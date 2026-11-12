---
id: RV-128
title: '[INS-014] Changing [project] agents after install syncs the agent files'
status: In Progress
assignee:
  - '@rv128'
created_date: '2026-11-09 04:03'
updated_date: '2026-11-12 02:44'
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
- [ ] #1 After editing [project] agents, one documented command adds the selected agents' files and removes the unselected ones
- [ ] #2 A CLAUDE.md in a project without claude has its ravdo block removed or kept by a documented rule
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
