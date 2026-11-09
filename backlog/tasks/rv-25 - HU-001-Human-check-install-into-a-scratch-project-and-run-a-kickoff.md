---
id: RV-25
title: '[HU-001] Human check: install into a scratch project and run a kickoff'
status: To Do
assignee: []
created_date: '2026-10-30 03:11'
updated_date: '2026-11-01 15:56'
labels:
  - P1
  - size-M
  - lane-human
  - needs-decision
milestone: m-2
dependencies:
  - RV-2
  - RV-10
priority: high
type: human
ordinal: 25000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Install ravdo into a new directory, run the kickoff for a small CLI, run one wave, then upgrade to a local second version.

## Why (user value)
Tests prove the tools; only a person can say whether the process reads well and the first hour is pleasant.

## Scope
Checklist with exact commands from a fresh directory; note anything confusing or missing and triage into tasks.

## Out of scope
Fixing findings (they become tasks).

## Verification
The human records findings in this task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Findings recorded, each triaged into a task or dismissed
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Agent-driven run 2026-10-31 in a scratch project (init -y, doctor, ready, check, kickoff, one two-worker wave on Sonnet, merge, run). Passed apart from the upgrade step (no ravdo upgrade yet) and the interactive init prompts (not run, no TTY). A person should still judge how the first hour reads.
Triage: launcher targets the wrong repo -> RV-94; trust prompt -> RV-95; hardcoded main -> RV-96; stale records index after accepting a record -> RV-97; check green with skipped gates -> RV-98; kickoff wording -> RV-99; upgrade step -> RV-100 (after RV-4); ravdo not on PATH / first commands -> folded into RV-24; workspace close needs --group -> folded into RV-71.

Human run 2026-11-08 in ~/src/rv-25-test (ravdo init, doctor, kickoff, accept ADR-0001, one one-worker wave). Kickoff committed vision, charter, ADR-0001, docs/research and nine tasks (rt-1..rt-9). The wave finished rt-1 (Go module, run(args, stdout, stderr), first test, CIR-0001) on main with no stray worktrees or branches; check is green.
Second wave: rt-2 + rt-3 as two Haiku workers in parallel, merged from feat/ branches, wave closed with CIR-0002/0003; no worktrees left, check green, attempts and outcomes harvested for both.
Findings:
- rt-1 was done by the coordinator itself (no worker), so it has no attempt telemetry; worker slices harvest fine -> RV-123.
- The coordinator claimed rt-2/rt-3 as @claude-rt2/@claude-rt3 before launch, then needed a fix-up commit to match the worker names (@rt2/@rt3) that launch prints. Open: claim ordering or name guidance in delegation.md.
- Upgrade step not run: blocked on RV-100.
Dismissed: the kickoff tasks looked missing at first because the kickoff wasn't finished (user error, not a defect).
<!-- SECTION:NOTES:END -->
