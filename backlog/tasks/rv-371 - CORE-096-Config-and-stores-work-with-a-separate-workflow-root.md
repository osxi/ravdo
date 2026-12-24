---
id: RV-371
title: '[CORE-096] Config and stores work with a separate workflow root'
status: In Progress
assignee:
  - '@rv371'
created_date: '2026-12-23T23:54:57Z'
updated_date: '2026-12-24T00:11:27Z'
field_updated_at:
  status: '2026-12-24T00:11:27.220Z'
  assignee: '2026-12-24T00:11:27.220Z'
  content: '2026-12-24T00:11:27.220Z'
labels:
  - P2
  - size-L
  - lane-core
milestone: m-11
dependencies: []
priority: medium
type: feature
ordinal: 368000
workflow_history:
  - at: '2026-12-23T23:54:57Z'
    status: To Do
  - at: '2026-12-24T00:11:27Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
First slice of RV-368; design in ADR-0009 (points 3 and 4). The option is for other projects: this repository keeps its configuration.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 With ravdo.workflow in the local git config, or RAVDO_WORKFLOW, ravdo reads ravdo.toml, the board, records and telemetry from that folder, also from a linked worktree
- [ ] #2 Board, records and telemetry adapters get the workflow root as RAVDO_ROOT and the code root as RAVDO_CODE_ROOT, and the bundled ones pass conformance
- [ ] #3 A configured link whose folder is missing fails with one message that says how to set it, and never falls back to the code repository
- [ ] #4 With no link set, nothing changes for new or existing projects
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv371: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->
