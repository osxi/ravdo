---
id: RV-129
title: '[EN-007] Release v0.2.0'
status: In Progress
assignee:
  - '@coordinator'
created_date: '2026-11-09 04:03'
updated_date: '2026-11-22 00:57'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-3
dependencies: []
priority: medium
type: chore
ordinal: 126000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Collects the changes since v0.1.0 into a tagged release, as RV-26 did. Known so far: [project] agents now selects the entry and worker files (RV-72); the Godot preset (RV-17).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 CHANGELOG has a 0.2.0 section naming every changed ravdo.toml key, including that agents now selects the installed agent files
- [x] #2 VERSION, the config shape snapshot and the managed blocks say 0.2.0, and v0.2.0 is tagged
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Wave 3 (2026-11-11) CHANGELOG items: new key policy.codex_starts_per_hour (RV-70); upgrade --sync-agents (RV-128); forced-upgrade replaced-files list (RV-106); local price override telemetry_prices.local.json (RV-76, CDR-0003 proposed); dated model price keys (RV-75).

CHANGELOG: board get returns an optional top-level path (RV-138); worker launch claims the task; finish/close commit board and records (RV-141); telemetry coordinator (RV-123).

Release 2026-11-21: done inline by the coordinator on main.
<!-- SECTION:NOTES:END -->
