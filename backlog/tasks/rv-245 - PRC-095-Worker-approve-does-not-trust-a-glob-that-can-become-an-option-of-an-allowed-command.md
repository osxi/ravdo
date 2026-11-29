---
id: RV-245
title: >-
  [PRC-095] Worker approve does not trust a glob that can become an option of an
  allowed command
status: Done
assignee:
  - '@rv245'
created_date: '2026-11-29 01:10'
updated_date: '2026-11-29 04:27'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 242000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-231.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `sed -n p *` (a file name can add a script that runs a command) and `grep x */x` (a folder `--file=..` reads `../x`) are denied or escalated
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
Approved 2026-11-28 (batch 7 of 12, wave 3): claude sonnet high. After RV-249 (approvals.py). Escalate rather than hard-deny.

2026-11-28 coordinator: run before RV-249 (zsh not yet installed). sed_risk() from RV-244 (CDR-0011, proposed) is the base; escalate only, so the result holds whatever the human decides.

Launched rv245: provider claude, model sonnet, effort high.

Human accepted CDR-0012 as is 2026-11-28; review-debt cleared.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Globs a file name can turn into an option now escalate except for cat, head, ls, pwd, tail and slash-free grep. CIR-0166; CDR-0012 proposed (review-debt). Follow-ups RV-258 (P2), RV-259, RV-260.
<!-- SECTION:FINAL_SUMMARY:END -->
