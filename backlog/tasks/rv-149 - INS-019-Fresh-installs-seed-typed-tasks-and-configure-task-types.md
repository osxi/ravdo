---
id: RV-149
title: '[INS-019] Fresh installs seed typed tasks and configure task types'
status: Done
assignee:
  - '@coordinator'
created_date: '2026-11-22 00:58'
updated_date: '2026-11-22 01:03'
labels:
  - P1
  - size-S
  - lane-install
milestone: m-3
dependencies: []
priority: high
type: bug
ordinal: 146000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found during RV-129: on a fresh `init --yes`, `ready` prints `board warning: PR-1 has no type` for the seeded kickoff. The seeds (install.KICKOFF, MAKE_CHECK_GREEN) carry no type, board create's payload has no type field (backlog_md.create_task drops it), and the scaffolded backlog/config.yml configures no task types. Present since v0.1.0 (RV-89).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A fresh init --yes prints no board warning from ready
- [x] #2 Seeded tasks carry a type (kickoff: human, make check green: chore)
- [x] #3 board create accepts an optional type: Backlog.md keeps it, backends without types ignore it, and plugins.md says so (narrowed from "every backend, covered by conformance": the task shape has no type key)
- [x] #4 The scaffolded Backlog.md config lists the task types the templates use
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
CIR-0067. Seeds typed (human, chore), Backlog.md config lists types, board create takes an optional type. AC #3 narrowed: backends without types ignore it. Reachable: yes, every fresh init.
<!-- SECTION:FINAL_SUMMARY:END -->
