---
id: RV-317
title: >-
  [PRC-144] Shipped Claude ask rules for git short letters do not fire on text
  after a heredoc or a later command
status: Done
assignee:
  - '@rv317'
created_date: '2026-12-21 00:40'
updated_date: '2026-12-21 17:01'
labels:
  - P3
  - size-S
  - review-debt
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 314000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-306.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a Bash call `git commit -m x; cat > reports/h.md <<'EOF'` whose heredoc holds ` -p` does not prompt in a live worker, while `git commit -p` still does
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
Second case seen in batch 11 (RV-304 worker): a chained git add/commit plus heredoc handoff prompted on `git add *--for*` from later text. Same root: the glob * spans past the command into later commands and heredoc bodies.

Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): settings lane W1, claude sonnet high. Live check: run probes in a detached git worktree of ravdo under ~/.herdr/worktrees/ravdo (a standalone scratch repo there hits a folder-trust dialog that must not be answered); use `claude -p ... --permission-mode default --model haiku --output-format json`; an ask rule shows as permission_denials. Commit as a separate Bash call and write the handoff with Write (RV-317 over-prompting).

Launched rv317: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0226 (docs/records/cir/0226-rv-317-when-later-text-makes-the-shipped-claude-git-ask-rules-prompt.md). No settings change; limit documented. Proposed CDR-0027 (review-debt). Follow-up RV-323.
<!-- SECTION:FINAL_SUMMARY:END -->
