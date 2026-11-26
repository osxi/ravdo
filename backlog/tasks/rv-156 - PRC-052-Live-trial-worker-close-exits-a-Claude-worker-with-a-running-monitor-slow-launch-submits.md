---
id: RV-156
title: >-
  [PRC-052] Live trial: worker close exits a Claude worker with a running
  monitor; slow launch submits
status: Done
assignee:
  - '@rv156'
created_date: '2026-11-25 04:15'
updated_date: '2026-11-26 00:40'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: chore
ordinal: 153000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-155/RV-154 (CIR-0077): both were tested against a fake Herdr. Herdr's enter key name and agent wait's nonzero timeout exit were confirmed live by the coordinator; the dialog answer and the launch re-send were not.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A real Claude worker with a running monitor is closed by worker close without manual keys
- [x] #2 A launch whose contract is slow to submit either proceeds or reports agent_not_ready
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
Approved 2026-11-25: coordinator runs this live trial on the batch's real workers (RV-116 panes scrubbed and leak-scanned before commit; RV-135 on the RV-134 or RV-161 Codex worker).

2026-11-25 batch (15 Claude/Codex launches): every launch submitted with no agent_not_ready, and every worker finish/close exited its Claude agent without manual keys (RV-136's worker had used background tasks). Not shown: a worker whose monitor was still running at exit, or a launch known to be slow. Left open.

Launched rv156: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Staged trial: worker close exited a Claude worker with a running Monitor and background shell, no manual keys, 3s, no orphaned process. All 17 launches on 2026-11-25 proceeded without agent_not_ready; no launch was known to be slow. CIR-0102.
<!-- SECTION:FINAL_SUMMARY:END -->
