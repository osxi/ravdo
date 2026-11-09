---
id: RV-11
title: '[PRC-005] Wave and integration playbooks, shared lessons'
status: Done
assignee:
  - '@rv11'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-4
dependencies:
  - RV-7
  - RV-9
priority: high
type: docs
ordinal: 11000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Write wave.md, integration.md and the shared lessons.md.

## Why (user value)
The loop that makes the process work (pick, approve, delegate, review, integrate, record) is written down once and kept current.

## Scope
Wave: pick ready disjoint slices, approval table, claim, launch, watch, review and correction rounds. Integration: one at a time, merge --no-ff, check for conflict markers, `check --full`, telemetry outcomes, CIR, follow-ups with criteria, gate label, worktree cleanup, push per policy and reading CI after. Lessons: the generic ones learned in the source project, scrubbed of project names.
Parity details from the source workflow. Integration order: merge --no-ff; check `git diff --name-only --diff-filter=U` before running anything else (a conflict marker once got committed); backlog-only conflicts keep main's side; format; `check --full`; record telemetry outcomes (check_full, corrections, accepted first_pass|after_rework|rejected, escalated_to, regression); confirm reachability from a fresh start before Done; mark Done; write the CIR from the handoff plus integration notes and what was not verified; file follow-ups each with an acceptance criterion; apply the debt label; exit the worker (Claude writes its cost totals only on exit) and only then run `telemetry harvest` (command-run data is lost with the worktree); remove worktree, branch and workspace; commit; push per policy and, when pushed, read the CI run for that commit. Wave: show the approval table (slice, tier, model, effort, reason) and wait for the go; record model and effort in the task notes and the CIR; tell the human in one line. Lessons also cover: never chain `check | tail && git commit`; fast checks under shared machine load (stop after two budget-only failures, the coordinator's full check is the gate); full-only tests near a behavior change; env-prefixed commands miss allowlist rules; no process kills by pattern; keep coordinator context small (durable state lives in the board, records, handoffs and telemetry so a `/clear` between waves loses nothing).

## Out of scope
Telemetry commands (CORE-004 onward) are referenced when they land.

## Verification
Doc test from PRC-001; the leak check (EN-001) over the new docs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 wave.md and integration.md describe the loop with the exact ravdo commands
- [x] #2 lessons.md holds the generic lessons and none of the source project's names
- [x] #3 Project lessons stay in the project's docs/process/lessons.md
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Added wave.md, expanded integration.md, added shared lessons.md; project lessons stay in docs/process/lessons.md.
<!-- SECTION:NOTES:END -->
