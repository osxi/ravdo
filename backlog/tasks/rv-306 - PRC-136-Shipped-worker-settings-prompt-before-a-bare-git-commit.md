---
id: RV-306
title: '[PRC-136] Shipped worker settings prompt before a bare git commit'
status: Done
assignee:
  - '@rv306'
created_date: '2026-12-20 22:40'
updated_date: '2026-12-21 00:40'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 303000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-285.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `git commit` and `git commit -a` prompt in a live Claude worker and are not allowed by `codex execpolicy check`, or the docs state why they cannot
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 3, settings lane: claude sonnet medium.

Launched rv306: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Exact ask rules for git commit, -a, --all in shipped Claude settings, seen live (CIR-0220); Codex cannot, documented. CDR-0024's line that the Claude settings are unchanged is now dated (raised to the human). Follow-up RV-317 (PRC-144): RV-288's rules prompted on heredoc text during this slice. Reachable: launch and upgrade.
<!-- SECTION:FINAL_SUMMARY:END -->
