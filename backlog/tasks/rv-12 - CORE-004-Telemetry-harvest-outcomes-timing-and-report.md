---
id: RV-12
title: '[CORE-004] Telemetry: harvest, outcomes, timing and report'
status: Done
assignee: []
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:57'
labels:
  - P1
  - size-L
  - lane-core
milestone: m-5
dependencies:
  - RV-1
priority: high
type: feature
ordinal: 12000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Port worker telemetry into framework/lib/ravdo/telemetry/: read-only harvest of Claude and Codex session logs, outcomes (check_full, corrections, accepted, escalated_to, regression), timed check/test runs, and the report.

## Why (user value)
Over time the data shows which provider/model/effort works for which kind of slice, instead of habit.

## Scope
Project-specific constants become config: task-id pattern from the prefix, branch pattern feat/<prefix>-N-slug, merge and done commit subjects, subsystems, hotspots from [hotspots], categories from [board]. Harvest reads only sessions whose cwd is this project's main checkout or a worktree of it. Prompts, tool inputs and outputs, paths and account ids are never stored. Append-only JSONL in telemetry/ (gitignored), last line per id wins.

## Out of scope
Prices (CORE-005), user store (CORE-006), suggestions (CORE-007).

## Verification
Synthetic Claude/Codex session fixtures for a temp project with prefix AB: only that project's sessions are harvested (a decoy from another cwd is ignored); outcomes fold correctly; the store never holds prompt text or paths.

## Risks / open questions
Session log formats are undocumented and may change: parse defensively, warn, never crash.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `ravdo telemetry harvest <ID>|--all` writes one attempt record per session of this project
- [x] #2 `ravdo telemetry outcome <ID> <signal> <value>` records and folds outcomes
- [x] #3 check/test runs append timing records
- [x] #4 `ravdo telemetry report` summarizes by provider, model, effort, category, size, period
- [x] #5 A decoy session from another directory is ignored; no prompt text, tool I/O, paths or account ids are stored
- [x] #6 No source-project data exists in the repo or the store; tests use synthetic fixtures only
<!-- AC:END -->
