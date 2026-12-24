---
id: RV-371
title: '[CORE-096] Config and stores work with a separate workflow root'
status: Done
assignee:
  - '@rv371'
created_date: '2026-12-23T23:54:57Z'
updated_date: '2026-12-24T01:08:00Z'
field_updated_at:
  status: '2026-12-24T01:08:00.142Z'
  assignee: '2026-12-24T00:11:27.220Z'
  content: '2026-12-24T01:08:00.142Z'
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
  - at: '2026-12-24T01:08:00Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
First slice of RV-368; design in ADR-0009 (points 3 and 4). The option is for other projects: this repository keeps its configuration.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 With ravdo.workflow in the local git config, or RAVDO_WORKFLOW, ravdo reads ravdo.toml, the board, records and telemetry from that folder, also from a linked worktree
- [x] #2 Board, records and telemetry adapters get the workflow root as RAVDO_ROOT and the code root as RAVDO_CODE_ROOT, and the bundled ones pass conformance
- [x] #3 A configured link whose folder is missing fails with one message that says how to set it, and never falls back to the code repository
- [x] #4 With no link set, nothing changes for new or existing projects
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv371: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: with ravdo.workflow in the local git config, or RAVDO_WORKFLOW, ravdo reads ravdo.toml, the board, records, telemetry and project plugins from a separate folder, also from a worktree. Merge 7898de4. Checked: check --full green; by the coordinator in a scratch project with the real Backlog.md CLI from a linked worktree (create, ready, records, a broken link), where the code checkout stayed clean. Hosted CI: both Linux jobs passed, macOS had no machine. CDR candidates dismissed: the absolute local link and plugins from the workflow folder follow ADR-0009, and two-folder conformance is a test detail; all are in plugins.md. No CIR needed. Reachable: clone the workflow repository and set the link; ravdo worker (RV-372) and switching (RV-373) follow.
<!-- SECTION:FINAL_SUMMARY:END -->
