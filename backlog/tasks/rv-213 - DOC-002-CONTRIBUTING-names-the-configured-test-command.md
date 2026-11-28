---
id: RV-213
title: '[DOC-002] CONTRIBUTING names the configured test command'
status: Done
assignee:
  - '@rv213'
created_date: '2026-11-27 04:17'
updated_date: '2026-11-28 17:54'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: docs
ordinal: 210000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-188.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 the Checks and CI section matches [commands] test in ravdo.toml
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
Approved 2026-11-27 (batch of 12, wave 4): claude haiku medium.

2026-11-28 human: wave 4 runs in the next session (batch approval of 2026-11-27 still holds; the gate is cleared).

Launched rv213: provider claude, model haiku, effort medium.

Integrated 2026-11-28: check --full green (276s), first pass. Reachable from a fresh start. CIR-0147. No follow-ups.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CONTRIBUTING's Checks and CI section names [commands] test (python3 tests/run.py) and test_full; a test keeps it in step with ravdo.toml. CIR-0147.
<!-- SECTION:FINAL_SUMMARY:END -->
