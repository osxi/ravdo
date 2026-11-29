---
id: RV-248
title: '[CORE-086] Doctor probes the tool behind a bare assignment prefix'
status: Done
assignee:
  - '@rv248'
created_date: '2026-11-29 01:22'
updated_date: '2026-11-29 03:58'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 245000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-235: command_tool unwraps only an env prefix.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with uvx absent, doctor reports missing uvx for a configured UV_CACHE_DIR=.uv-cache uvx command (no env)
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
Approved 2026-11-28 (batch 7 of 12, wave 4): codex gpt-6.1-sol medium. doctor_checks.py; independent of the changelog lane.

Launched rv248: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Doctor probes the tool behind a bare NAME=value prefix (e.g. uvx). CIR-0168. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
