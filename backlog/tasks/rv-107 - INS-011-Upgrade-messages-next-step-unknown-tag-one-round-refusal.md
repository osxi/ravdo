---
id: RV-107
title: '[INS-011] Upgrade messages: next step, unknown tag, one-round refusal'
status: Done
assignee:
  - '@rv107'
created_date: '2026-11-01 19:51'
updated_date: '2026-11-25 03:06'
labels:
  - P3
  - size-S
  - lane-install
milestone: m-3
dependencies:
  - RV-4
priority: low
type: chore
ordinal: 105000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Upgrade messages guide the user to the next step.

## Why (user value)
Found in the RV-100 scratch run (2026-11-01). Each point below is small, together they make the first upgrade smoother.

## Scope
1. `upgrade --check` ends with the exact command to run (including --from for a local install) and explains "source: local".
2. An unknown `--to` tag says "tag vX not found at <source>" and lists available tags, instead of the raw git clone error and temp path.
3. With an uncommitted edit to a managed file, the dirty-tree refusal also mentions that managed files differ from the lock, so one round suffices.
4. `--check` and the real upgrade word the managed-file refusal the same way.

## Out of scope
Behavior changes.

## Verification
Assert each message in tests/test_upgrade.py.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 check ends with the command to run
- [x] #2 An unknown tag lists the available tags and hides the raw git error
- [x] #3 The dirty-tree refusal also names differing managed files
- [x] #4 Both refusals use the same wording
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
Launched rv107: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0071. upgrade --check ends with the next command; an unknown tag lists available tags; the refusals share one wording. Reachable: yes.
<!-- SECTION:FINAL_SUMMARY:END -->
