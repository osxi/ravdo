---
id: RV-313
title: >-
  [PRC-142] Shipped Claude settings ask for `git status -v` and short git
  letters after two or more flag letters
status: In Progress
assignee:
  - '@rv313'
created_date: '2026-12-20 23:55'
updated_date: '2026-12-21 17:10'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 310000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-288.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git status -v` and `git commit -aie -m x` prompt in a live worker while `git commit -am x` does not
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): settings lane W2 (after RV-317, same settings file), claude sonnet high. Live check: run probes in a detached git worktree of ravdo under ~/.herdr/worktrees/ravdo (a standalone scratch repo there hits a folder-trust dialog that must not be answered); use `claude -p ... --permission-mode default --model haiku --output-format json`; an ask rule shows as permission_denials. Commit as a separate Bash call and write the handoff with Write (RV-317 over-prompting).

Launched rv313: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
