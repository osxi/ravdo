---
id: RV-288
title: '[PRC-127] Cover short git letters in the shipped Claude settings'
status: Done
assignee:
  - '@rv288'
created_date: '2026-12-05 18:46'
updated_date: '2026-12-20 23:55'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 285000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-283.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `git commit -ae -m x` and `git add -f x` prompt in a live worker without prompting for `git add src/a-f.py`
- [x] #2 `git commit -n -m x` prompts in a live worker (added from RV-284)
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 2, settings lane: claude sonnet medium. Scope now includes -n (per RV-285 follow-up); read RV-299's result first.

Launched rv288: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped Claude settings ask before risky short letters of git add/commit, alone or after one flag letter (CIR-0216). Coordinator live check with headless haiku: -ae, -n, add -f held; git status ran. git add src/a-f.py not prompting is covered by the matcher test. Follow-up RV-313 (PRC-142). Reachable: new workers and upgrade.
<!-- SECTION:FINAL_SUMMARY:END -->
