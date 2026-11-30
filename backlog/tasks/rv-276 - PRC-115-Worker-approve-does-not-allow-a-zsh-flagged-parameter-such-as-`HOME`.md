---
id: RV-276
title: >-
  [PRC-115] Worker approve does not allow a zsh flagged parameter such as
  `$=HOME`
status: Done
assignee:
  - '@rv276'
created_date: '2026-11-29 21:49'
updated_date: '2026-11-30 00:26'
labels:
  - size-S
  - P0
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 273000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-269.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `cat $=HOME/x`, `cat "$~HOME/x"`, `cat $^HOME/x`, `ls $+HOME` and `git diff --output $=HOME/x` are not allowed
- [x] #2 `sed -n p $=''-e'1e id' notes.txt`, `sed -n p $=''-i notes.txt`, `cat $=''/etc/hostname` and `cat $=''../x` are not allowed
- [x] #3 `git commit $=''--amend` is not allowed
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
2026-11-29 coordinator: raised to P0; RV-270's proposed follow-up (an option or path behind a dropped zsh flag) is folded in as criterion 2. In default zsh 5.9 the worker saw the allowed sed line run id. Not part of batch 8; waits for the human's approval. Escalate rather than hard-deny.

Approved by the human 2026-11-29 (interactive) as a 13th slice of batch 8, after RV-260 (approvals.py): claude sonnet high. Escalate rather than hard-deny; no line newly allowed. Check in real zsh.

2026-11-29 coordinator: criterion 3 added from RV-260's handoff. RV-282 runs after it (approvals.py).

Launched rv276: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
worker approve escalates a live $ before =, ^, ~, + or a non-ASCII character, which zsh expands or drops and bash keeps as text. CIR-0186. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
