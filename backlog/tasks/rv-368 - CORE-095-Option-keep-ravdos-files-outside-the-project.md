---
id: RV-368
title: '[CORE-095] Option: keep ravdo''s files outside the project'
status: To Do
assignee: []
created_date: '2026-12-23T20:50:58Z'
updated_date: '2026-12-23T23:55:43Z'
field_updated_at:
  content: '2026-12-23T23:55:43.366Z'
labels:
  - P2
  - size-L
  - lane-core
milestone: m-11
dependencies:
  - RV-371
  - RV-372
  - RV-373
  - RV-374
priority: medium
type: feature
ordinal: 365000
workflow_history:
  - at: '2026-12-23T20:50:59Z'
    status: To Do
  - at: '2026-12-23T23:55:43Z'
    checked: {ac: [1]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Requested by the human on 2026-12-23, for projects whose workflow is sensitive. Today the board, records, handoffs, process docs and the framework itself live in the project's own repository, so everyone who can read the code can read them. Offer an option to keep them in a separate repository. The default stays as it is now.

Settle first, with the human, in an ADR: which files move (board, records, reports, charter and process docs, .ravdo, ravdo.toml); what may stay in the code repository, since AGENTS.md, CLAUDE.md, branch names, commit messages and CI also reveal the workflow; how the two are linked without naming the private one in the public one; how worktrees, the worker sandbox, worker finish, CI and upgrade work across two repositories. The board, records and telemetry stores are already plugins (ADR-0006, ADR-0007) and may carry part of it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 An ADR accepted by the human says which files move, what stays, and how the two repositories are linked
- [ ] #2 With the option on, init, a full wave (launch, check, finish) and upgrade work, and the code repository holds only the files the ADR lists
- [ ] #3 With the option off, which is the default, nothing changes for new or existing projects
- [ ] #4 check fails with a clear message when a file that belongs in the separate project is about to be committed to the code repository
- [ ] #5 The guide says when to use the option and how to move an existing project there and back
- [ ] #6 The external version is pinned by version and checksum, and ravdo refuses to run on a mismatch
- [ ] #7 Setup works from a private repository or mirror with the existing Git login, locally and in CI, fails clearly without access, and needs the network only once per version
- [ ] #8 Paths under .ravdo/ that AGENTS.md, CLAUDE.md and project scripts use still work
- [ ] #9 One command switches each way and warns that Git history keeps the old copies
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
Review notes passed on by the human, 2026-12-23. They add a second reading of external: ravdo itself is fetched, not bundled. The ADR decides whether the option covers that, a separate private project for the workflow files, or both.
- Pinning: commit a small launcher plus the version and checksum; refuse to run on a mismatch. External never means the newest version.
- Private sources: fetch from a private repository or internal mirror with the existing Git login, locally and in CI; a clear error when access is missing.
- Offline: a shared cache of downloaded versions, so only the first setup needs the network. Sandboxed workers have no network, so the cache must be readable there.
- Agent instructions: AGENTS.md and CLAUDE.md point to files under .ravdo/docs/; those paths must still work.
- Project dependencies: project scripts call presets inside .ravdo/, so presets need a stable path.
- Switching: one command each way, with a warning that switching does not remove old copies from Git history.

Human decisions 2026-12-23, input for the ADR: (1) outside covers both readings, in two steps: first a separate private repository for the board, records and process docs, then ravdo itself fetched by pinned version and checksum. (2) The code repository may show only small neutral stubs (AGENTS.md, CLAUDE.md, a pinned launcher), none naming the private repository; ravdo.toml does not stay there. The implementation slices are filed after the ADR is accepted and need their own approval.

Human, 2026-12-23: this is an option for other projects. ravdo's own repository keeps its current configuration; never switch it.

ADR-0009 accepted by the human 2026-12-23. Implementation: RV-371 (two roots), RV-372 (wave), RV-373 (switching, stubs, guard), RV-374 (pinned fetch). This task stays open for a final run over all criteria in a scratch project.
<!-- SECTION:NOTES:END -->
