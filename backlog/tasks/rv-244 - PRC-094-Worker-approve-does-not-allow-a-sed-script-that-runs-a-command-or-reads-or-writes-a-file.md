---
id: RV-244
title: >-
  [PRC-094] Worker approve does not allow a sed script that runs a command or
  reads or writes a file
status: In Progress
assignee:
  - '@rv244'
created_date: '2026-11-29 01:10'
updated_date: '2026-11-29 02:14'
labels:
  - P1
  - size-S
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 241000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-231.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `sed -n '1e git push' notes.txt`, `sed -n 'w /tmp/x' notes.txt` and `sed -n 'r ../secret' notes.txt`, all allowed today, are denied or escalated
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
Approved 2026-11-28 (batch 7 of 12, wave 1): claude sonnet high. approvals.py: RV-249, RV-245, RV-241 run after it. Escalate rather than hard-deny.

Launched rv244: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
