---
id: doc-cir-175
title: 'CIR-0175: RV-264: Codex workers prompt before changelog acceptance'
type: other
created_date: '2026-11-29'
---

# CIR-0175: RV-264: Codex workers prompt before changelog acceptance

Worker: codex gpt-6.1-sol medium.

Status: done 2026-11-29 · Tasks: RV-264 · Decisions: None · Commits: b1fded1

**Scope / outcome.** Shipped Codex worker rules require approval for both relative spellings of ravdo changelog, so the broad ravdo allow rule cannot silently authorize acceptance of a released correction.

**Changes.** Added a prompt rule, actual execpolicy regression checks that skip when Codex is absent, worker README guidance, and an Unreleased changelog entry.

**Verification.** Six failing execpolicy subtests captured RED. Full worker suite passed GREEN. Full repository check: `All checks passed. (404s)`. Privacy scan clean. Format left 161 files unchanged. Final fast check: `All checks passed. (345s)`.

**Deviations.** One rule covers both command spellings; the whole changelog subcommand prompts consistently with the existing policy.

**Discoveries and limits.** Prompt rules override broad allows in the actual Codex evaluator. Existing workers retain their copied rules. This guards the command and does not prevent direct edits to the changelog acceptance record, as CIR-0169 already notes.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: `worker launch` copies the shipped rules into each new Codex worktree; installed projects get them after a release and `upgrade`. Running workers keep their copies.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (269s); pushed. Hosted CI passed (the execpolicy tests skip without Codex). The coordinator also ran `codex execpolicy check` (codex-cli 0.172.0) on the branch: both spellings prompt. No live approval dialog was exercised. No CDR candidate.
