---
id: RV-177
title: '[PRC-064] A quoted grep pattern with brackets is not denied'
status: Done
assignee:
  - '@rv177'
created_date: '2026-11-26 03:49'
updated_date: '2026-11-26 20:28'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 174000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `grep -E "/home/[^/]+" notes.txt` is not denied while unquoted `grep /etc/*` still is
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
Approved 2026-11-26 (batch of 12, wave 2): claude sonnet medium. Runs after RV-174 (same approvals.py).

Launched rv177: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0124. A quoted or escaped glob in a grep pattern no longer counts as a path, but only on lines the policy reads like bash (guards keep every base deny; differential 300k lines). One correction round closed a deny-to-allow regression. Follow-up RV-196 (P2): grep '<' notes.txt /etc/passwd is still allowed on base and branch.
<!-- SECTION:FINAL_SUMMARY:END -->
