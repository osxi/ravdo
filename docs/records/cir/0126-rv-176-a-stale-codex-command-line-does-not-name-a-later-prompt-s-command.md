---
id: doc-cir-126
title: 'CIR-0126: RV-176: a stale Codex command line does not name a later prompt''s command'
type: other
created_date: '2026-11-26'
---

# CIR-0126: RV-176: a stale Codex command line does not name a later prompt's command

**Title:** RV-176: a stale Codex command line does not name a later prompt's command

Status: done 2026-11-26 · Tasks: RV-176 · Decisions: None · Commits: 70236ea

**Scope / outcome.** An old Codex `$` line further up the pane no longer names the command of a
later prompt, so `auto = true` cannot answer from it.

**Changes** (significant only). approvals.py `parse()`; tests; worker-approvals.md; CHANGELOG.

**Verification** RED (4 failures; `auto` answered yes from a stale line) then GREEN; six related
modules passed with `--full`; fast check `All checks passed. (122s)`. Not verified: a live or
captured Codex pane. Worker: claude sonnet medium.

**Deviations.** A Codex command shown on several lines is now unparsed and escalates, including one
a deny rule would have matched on its first line.

**Discoveries and limits.** The old parser judged only the first line of a multi-line Codex
command. Read from code, not tested: a stale `Reason:` line can still be shown for a later prompt.

**Follow-ups** (task ids). PRC-073 task, id assigned when filed.

## Implementation notes (worker)

## Integration notes (coordinator)
