---
id: RV-99
title: '[PRC-022] Kickoff task wording matches the agent-led kickoff'
status: Done
assignee:
  - '@rv99'
created_date: '2026-11-01 15:56'
updated_date: '2026-11-26 04:29'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: low
type: docs
ordinal: 97000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 scratch run (2026-10-31).

The seeded kickoff task is lane-human with the title 'Kickoff: vision, charter, first records and tasks', while kickoff.md says an agent leads the conversation and the human answers. A new user cannot tell who does what. Reword the seeded task and the init 'next' line.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The seeded kickoff task says the agent leads and the human answers and accepts
- [x] #2 init's next-step line and kickoff.md agree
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
Approved 2026-11-25 (batch of 12, wave 4): claude haiku medium.

Launched rv99: provider claude, model haiku, effort medium.

2026-11-25 coordinator: merged, check --full green. claude haiku medium. Reachable: ravdo init in a new directory prints the new next line and seeds the reworded HU-001 task.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Seeded kickoff task, init next line and kickoff.md say the agent leads and the human answers and accepts. CIR-0112.
<!-- SECTION:FINAL_SUMMARY:END -->
