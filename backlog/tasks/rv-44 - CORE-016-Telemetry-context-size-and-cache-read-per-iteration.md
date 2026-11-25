---
id: RV-44
title: '[CORE-016] Telemetry: context size and cache-read per iteration'
status: Done
assignee:
  - '@rv44'
created_date: '2026-10-31 00:46'
updated_date: '2026-11-25 15:28'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-8
dependencies:
  - RV-12
priority: medium
type: feature
ordinal: 44000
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
- [x] #1 Attempts record peak context, cache_read and cache_write when the source provides them
- [x] #2 telemetry report --by size,period shows average context per attempt
- [x] #3 Missing fields degrade to blank, not an error
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-25 (batch of 15, wave 5): claude opus medium.

Launched rv44: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0098 (docs/records/cir/0098-telemetry-records-context-size-and-cache-reads-and-writes-per-attempt.md). Follow-up RV-166.
<!-- SECTION:FINAL_SUMMARY:END -->
