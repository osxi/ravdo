---
id: RV-175
title: '[PRC-062] Worker approve once does not answer an unrecognized prompt unjudged'
status: Done
assignee:
  - '@rv175'
created_date: '2026-11-26 03:49'
updated_date: '2026-11-27 05:06'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 172000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `--once` on a prompt with no parsed command is refused or needs a second explicit flag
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
Approved 2026-11-26 (batch of 12, wave 3): claude sonnet medium. Human: --once on a prompt with no parsed command is refused outright (no second flag).

Launched rv175: provider claude, model sonnet, effort medium.

2026-11-26 coordinator: review-debt. With RV-176, an unparsed prompt or a wrapped Codex command can now be answered yes only in the worker's pane (delegation.md no longer says the human is never sent there). Judge whether that cost is acceptable; RV-170 measures it on real Codex panes.

2026-11-26 human: acceptable that an unparsed prompt or wrapped Codex command is answered yes only in the worker's pane. Review-debt cleared.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0125. --once and --always are refused (exit 1, nothing sent) on a prompt with no parsed command; ESCALATE offers only --deny there (human 2026-11-26: refuse outright; --always added as the broader yes). Follow-ups RV-197, RV-198.
<!-- SECTION:FINAL_SUMMARY:END -->
