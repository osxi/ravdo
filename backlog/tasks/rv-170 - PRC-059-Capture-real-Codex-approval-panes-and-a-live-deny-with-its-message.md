---
id: RV-170
title: '[PRC-059] Capture real Codex approval panes and a live deny with its message'
status: Done
assignee:
  - '@rv170'
created_date: '2026-11-26 00:39'
updated_date: '2026-12-06 15:53'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: chore
ordinal: 167000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-116: only one Claude fixture is real; Codex fixtures are still hand-written. The wait-before-message fix in launcher_herdr.answer ran only against a fake Herdr. Simple in-worktree Claude commands (python3 -c, touch) ran without a prompt under manual mode while Herdr briefly reported blocked, so a deny needs a command Claude really prompts for (a pipe or heredoc did).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A real Codex approval pane is captured, scrubbed and used as a fixture
- [x] #2 A live worker approve --deny delivers its guidance message after the key on real Herdr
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
2026-11-25 coordinator: herdr agent wait --until X returns at once when the agent is already in state X (seen live), so the worker's worry that an already-idle worker times out does not apply; idle is a valid --until value.

Approved by the human 2026-12-05 (interactive) as batch 9, wave 4, install-lane slot (live Codex panes, uses Codex quota): claude sonnet medium. Runs in a wave with no Codex worker.

Launched rv170: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A real Codex 0.172 approval pane is a test fixture, and a live worker approve --deny on real Herdr delivered its guidance after the key. CIR-0197. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
