---
id: RV-8
title: '[PRC-002] Worker launch/watch templated, and `ravdo worker`'
status: To Do
assignee: []
created_date: '2026-10-30 03:11'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-4
dependencies:
  - RV-7
  - RV-28
priority: medium
ordinal: 8000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Generalize tools/worker/launch.sh and watch.sh and the permission files into framework/worker/, filled from ravdo.toml; expose `ravdo worker launch|watch`.

## Why (user value)
A coordinator can start a Herdr worker on a task in one command, with the contract and the right permissions, and get one line per event worth acting on.

## Scope
Branch pattern feat/<prefix>-N-slug, workspace label, handoff file in the ignored reports/, claude and codex kinds, the HANDOFF COMPLETE rule, correction-round text. Permissions allow .ravdo/ravdo, git add/commit/status/diff/log/show, and read tools; deny push, remote and gh.

## Out of scope
Running without Herdr (documented in PRC-001).

## Verification
Tests with a fake `herdr` on PATH: launch builds the right commands and contract; watch emits READY, BLOCKED, dirty and gone events in order.

## Risks / open questions
Herdr's CLI output is not a stable API: pin what the scripts rely on in the docs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `ravdo worker launch` creates the worktree, installs permissions, starts the agent and sends the filled contract
- [ ] #2 `ravdo worker watch` prints READY, BLOCKED, dirty-handoff, idle and gone events
- [ ] #3 Tests with a fake herdr cover launch and watch
- [ ] #4 ravdo worker launch and watch run through the command dispatch table so a project can override them with an executable in any language
<!-- AC:END -->
