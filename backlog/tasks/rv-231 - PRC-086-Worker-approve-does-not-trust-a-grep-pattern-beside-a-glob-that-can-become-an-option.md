---
id: RV-231
title: >-
  [PRC-086] Worker approve does not trust a grep pattern beside a glob that can
  become an option
status: In Progress
assignee:
  - '@rv231'
created_date: '2026-11-28 00:39'
updated_date: '2026-11-29 00:30'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 228000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-205.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `grep /etc/passwd *`, which reads that file when the worktree holds a file named `-e`, is denied or escalated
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
Approved 2026-11-28 (batch of 12, wave 2): claude sonnet high. After RV-230 (approvals.py). Escalate rather than hard-deny.

Launched rv231: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
