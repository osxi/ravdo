---
id: doc-cir-169
title: 'CIR-0169: RV-241: a worker cannot accept a released changelog section unprompted'
type: other
created_date: '2026-11-28'
---

# CIR-0169: RV-241: a worker cannot accept a released changelog section unprompted

Worker: claude sonnet medium.

Status: done 2026-11-28 · Tasks: RV-241 · Decisions: None (candidate dismissed) · Commits: ff0db05

**Scope / outcome.** `worker approve` escalates `ravdo changelog` commands and the shipped Claude
worker settings ask before them; before, the `.ravdo/ravdo` allow rule let a worker run
`changelog accept` unprompted.

**Changes** (significant only). `approvals.py`: `changelog_risk()`. `claude-settings.json`: `ask`
list. Tests, `worker-approvals.md`, `checks.md`, `delegation.md`, CHANGELOG.

**Verification** RED: 21 failures and 1 error. GREEN: 14 modules under `test --full` (one doc
wording failure fixed and rerun); worker `check --jobs 4`: `All checks passed. (423s)`. Not
verified: a live Claude prompt, non-Linux.

**Deviations.** Whole subcommand escalates; Codex rules unchanged.

**Discoveries and limits.** The Claude `ask` match is textual. A worker can still change
`.ravdo-changelog.json` with the allowed edit tools, or through code that `test` runs: this closes
the command, not every way to self-accept.

**Follow-ups** (task ids). RV-263 (PRC-108, P2), RV-264 (PRC-109, P2), RV-265 (PRC-110).

## Implementation notes (worker)

Reachable through `worker approve`, `worker watch` and `worker launch`.

## Implementation notes (worker)

Reachable: `.ravdo/ravdo worker launch` copies the new settings into a new Claude worktree, and
`worker approve` and `worker watch` use the policy by default. Installed projects get both with a
release and `upgrade`. RV-249 follows on `approvals.py`.

## Integration notes (coordinator)

Merged with `worker finish` (the first run's result was lost; the rerun found the merge in place); `check --full` green (288s); pushed. CDR candidate (`ravdo changelog` escalates with no opt-out) dismissed: it is the task's criterion under the human's standing escalate-rather-than-deny default.
