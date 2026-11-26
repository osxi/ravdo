---
id: RV-174
title: '[PRC-061] Shell expansions cannot hide a path outside the worktree'
status: Done
assignee:
  - '@rv174'
created_date: '2026-11-26 03:49'
updated_date: '2026-11-26 19:19'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 171000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `cat {a,/etc/passwd}` and `cat $HOME/x` are not allowed (both are allowed today)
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
Approved 2026-11-26 (batch of 12, wave 1): claude sonnet medium. Human: a path hidden by an expansion (brace, $VAR, ~) is not auto-allowed; it escalates (exit 3), not a hard deny. approvals.py: serial with RV-177/175/176.

Launched rv174: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0117. A live $, brace list/sequence or hidden ~ (after = or :) now escalates (exit 3) instead of allowing; leading literal ~ and visible outside paths stay deny (stricter reading of the human note). Follow-up RV-189 (globs). Reachable: worker approve in any project.
<!-- SECTION:FINAL_SUMMARY:END -->
