---
id: RV-368
title: '[CORE-095] Option: keep ravdo''s files in a separate private project'
status: To Do
assignee: []
created_date: '2026-12-23T20:50:58Z'
labels:
  - P2
  - size-L
  - lane-core
milestone: m-11
dependencies: []
priority: medium
type: feature
ordinal: 365000
workflow_history:
  - at: '2026-12-23T20:50:59Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Requested by the human on 2026-12-23, for projects whose workflow is sensitive. Today the board, records, handoffs, process docs and the framework itself live in the project's own repository, so everyone who can read the code can read them. Offer an option to keep them in a separate repository. The default stays as it is now.

Settle first, with the human, in an ADR: which files move (board, records, reports, charter and process docs, .ravdo, ravdo.toml); what may stay in the code repository, since AGENTS.md, CLAUDE.md, branch names, commit messages and CI also reveal the workflow; how the two are linked without naming the private one in the public one; how worktrees, the worker sandbox, worker finish, CI and upgrade work across two repositories. The board, records and telemetry stores are already plugins (ADR-0006, ADR-0007) and may carry part of it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 An ADR accepted by the human says which files move, what stays, and how the two repositories are linked
- [ ] #2 With the option on, init, a full wave (launch, check, finish) and upgrade work, and the code repository holds only the files the ADR lists
- [ ] #3 With the option off, which is the default, nothing changes for new or existing projects
- [ ] #4 check fails with a clear message when a file that belongs in the separate project is about to be committed to the code repository
- [ ] #5 The guide says when to use the option and how to move an existing project there and back
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
