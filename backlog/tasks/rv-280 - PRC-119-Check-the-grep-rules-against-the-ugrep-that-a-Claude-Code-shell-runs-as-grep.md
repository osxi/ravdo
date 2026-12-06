---
id: RV-280
title: >-
  [PRC-119] Check the grep rules against the ugrep that a Claude Code shell runs
  as grep
status: In Progress
assignee:
  - '@rv280'
created_date: '2026-11-29 22:17'
updated_date: '2026-12-06 15:19'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: spike
ordinal: 277000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-258.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 each option the policy reads as a grep flag or pattern is probed against that ugrep and any difference is escalated or recorded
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
Approved by the human 2026-12-05 (interactive) as batch 9, wave 4, approvals lane: claude sonnet medium. ugrep 7.4.2 is at /usr/bin/ugrep, but first confirm from inside a Claude worker shell which grep actually runs.

Launched rv280: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
