---
id: RV-232
title: '[PRC-087] Retire the redirect guard after named redirects are read'
status: Done
assignee:
  - '@rv232'
created_date: '2026-11-28 00:39'
updated_date: '2026-11-29 02:01'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: chore
ordinal: 229000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-205.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `grep "/etc/[x]" notes.txt > out.txt` is allowed and a bash differential finds no outside read on a newly allowed line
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
Approved 2026-11-28 (batch of 12, wave 4): claude sonnet high. After RV-230 and RV-218 (approvals.py). If the bash differential is unclear, keep the guard (escalate).

2026-11-28 coordinator: RV-230 left the live_globs redirect guard untouched; test_a_quoted_glob_is_not_trusted_beside_a_redirect_bash_may_name expects deny beside {v}> and relies on it. Retiring the guard there turns those lines into escalations (acceptable: escalate, never allow).

Launched rv232: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Quoted grep glob trusted beside any redirect; bash differential clean. CIR-0161 (rests on CDR-0010). Follow-up RV-249 (P1, dash redirects).
<!-- SECTION:FINAL_SUMMARY:END -->
