---
id: RV-44
title: '[CORE-016] Telemetry: context size and cache-read per iteration'
status: To Do
assignee: []
created_date: '2026-10-31 00:46'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-8
dependencies:
  - RV-12
ordinal: 44000
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Measure whether the context measures help.

## Scope
Harvest peak and average context tokens plus cache-read and cache-write per attempt and per task size; report them in `telemetry report` and show deltas by period. Stays local, never routes work.

## Verification
Harvest fixtures for Claude and Codex transcripts.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Attempts record peak context, cache_read and cache_write when the source provides them
- [ ] #2 telemetry report --by size,period shows average context per attempt
- [ ] #3 Missing fields degrade to blank, not an error
<!-- AC:END -->
