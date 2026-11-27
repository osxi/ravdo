---
id: RV-192
title: '[CORE-076] Privacy scan reads an ssh:// git URL as a remote, not an email'
status: Done
assignee:
  - '@rv192'
created_date: '2026-11-26 19:57'
updated_date: '2026-11-27 03:12'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 189000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-186.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a line with an ssh URL for user git on github.com and path owner/repo.git is not reported while a real address on the same line is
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
Approved 2026-11-26 (batch of 12, wave 1): codex gpt-6.1-sol medium. privacy_scan.py: RV-193 runs after it.

Launched rv192: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0127. An ssh:// git URL with an owner/repo path is read as a remote, not an email; another address on the line is still reported. Reachable from a fresh start via scan and check. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
