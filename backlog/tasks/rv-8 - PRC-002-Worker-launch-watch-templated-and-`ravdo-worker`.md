---
id: RV-8
title: '[PRC-002] Worker launch/watch templated, and `ravdo worker`'
status: Done
assignee:
  - '@claude'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:57'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-4
dependencies:
  - RV-7
  - RV-28
priority: high
type: feature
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
Parity details from the source workflow: the watcher speaks only on BLOCKED, READY, a finished handoff over a dirty worktree, ~10 minutes idle, and gone. READY needs the agent not working, `HANDOFF COMPLETE` as the handoff's last line, commits on the branch beyond a given count, a clean worktree, and optionally a required phrase (for correction rounds, e.g. "Review fixes"). The launcher takes env overrides: the workspace to open from (a closed workspace moves focus to another project and breaks `--base main`) and the agent name (two parts of one task at once). A trust prompt on first launch returns `agent_not_ready`: read the pane, confirm with send-keys, wait for idle. Codex starts with explicit model, reasoning effort, workspace-write sandbox and on-request approvals, and gets the contract essentials because it does not read CLAUDE.md. The handoff lives in the worktree's ignored `reports/`, and an untracked or force-added handoff is flagged before merge. The claim step (status In Progress, assignee) is printed as a reminder, and the watch line is printed for arming a Monitor.

## Out of scope
Running without Herdr (documented in PRC-001).

## Verification
Tests with a fake `herdr` on PATH: launch builds the right commands and contract; watch emits READY, BLOCKED, dirty and gone events in order.

## Risks / open questions
Herdr's CLI output is not a stable API: pin what the scripts rely on in the docs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `ravdo worker launch` creates the worktree, installs permissions, starts the agent and sends the filled contract
- [x] #2 `ravdo worker watch` prints READY, BLOCKED, dirty-handoff, idle and gone events
- [x] #3 Tests with a fake herdr cover launch and watch
- [x] #4 ravdo worker launch and watch run through the command dispatch table so a project can override them with an executable in any language
- [x] #5 The watcher's READY, correction-round and dirty-handoff rules, workspace and agent-name overrides, trust-prompt handling and Codex launch flags match the source workflow
<!-- AC:END -->
