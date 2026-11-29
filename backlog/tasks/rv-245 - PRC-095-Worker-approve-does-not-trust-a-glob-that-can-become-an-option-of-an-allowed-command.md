---
id: RV-245
title: >-
  [PRC-095] Worker approve does not trust a glob that can become an option of an
  allowed command
status: To Do
assignee: []
created_date: '2026-11-29 01:10'
updated_date: '2026-11-29 02:13'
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
- [ ] #1 `sed -n p *` (a file name can add a script that runs a command) and `grep x */x` (a folder `--file=..` reads `../x`) are denied or escalated
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-28 (batch 7 of 12, wave 3): claude sonnet high. After RV-249 (approvals.py). Escalate rather than hard-deny.
<!-- SECTION:NOTES:END -->
