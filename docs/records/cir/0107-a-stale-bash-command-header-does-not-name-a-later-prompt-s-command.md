---
id: doc-cir-107
title: 'CIR-0107: A stale Bash command header does not name a later prompt''s command'
type: other
created_date: '2026-11-25'
---

# CIR-0107: A stale Bash command header does not name a later prompt's command

Status: done 2026-11-25 · Tasks: RV-169 · Decisions: none · Commits: 3ce7530

**Scope / outcome.** Old `Bash command` text no longer names the command of a later prompt.
**Changes.** approvals.py (`passed`, `BASH_QUESTION`, `BREAK`), tests, worker-approvals.md, CHANGELOG.
**Verification** RED then GREEN with synthetic panes; final check passed (147s). Not verified: reproduction on a live pane.
**Deviations.** Requires the exact live question; Codex unchanged.
**Discoveries and limits.** Unrecognized prompts accept `--once` unjudged. Reachable: yes.
**Follow-ups.** RV-175, RV-176.

## Implementation notes (worker)

## Integration notes (coordinator)
