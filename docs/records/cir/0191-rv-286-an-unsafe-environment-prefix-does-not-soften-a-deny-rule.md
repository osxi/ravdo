---
id: doc-cir-191
title: 'CIR-0191: RV-286: an unsafe environment prefix does not soften a deny rule'
type: other
created_date: '2026-12-05'
---

# CIR-0191: RV-286: an unsafe environment prefix does not soften a deny rule

Worker: claude sonnet high.

Status: done 2026-12-05 · Tasks: RV-286 · Decisions: CDR-0016 (corrects its RV-286 consequence) · Commits: 2f838fe

**Scope / outcome.** `worker approve` denies a line a deny rule matches even when it sets a variable that escalates on its own (`GIT_DIR=x git push`), so `--once` is refused; before, the unsafe name escalated the line first and `--once` was accepted.

**Changes** (significant only). `approvals.judge`: an `UNSAFE_ENV` name records its reason, the deny and outside-the-worktree rules run, then the line escalates with that reason before any other escalation. Tests, `worker-approvals.md`, CHANGELOG.

**Verification** RED: 10 failures in `test_approvals`, then OK. Seeded 4000-line differential (old against new, under `timeout 300`): no line to or from allow, no deny lost, 1217 escalate-to-deny lines, each with an unsafe name. Worker `check --jobs 4`: `All checks passed. (490s)`. Not verified: a live prompt, other shells.

**Deviations.** An unsafe name with an outside-the-worktree path (`LD_PRELOAD=/lib/x.so git status`) is now denied, as `FOO=/etc/x git status` already was. The task note "escalate rather than hard-deny" (copied from RV-282) is read as: an unsafe name alone still escalates; only a deny rule or an outside path denies.

**Discoveries and limits.** None.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: `worker approve` and `worker watch` use the policy by default; installed projects get it with a release and `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Hosted CI passed. The coordinator's `--once` caveat on env-prefixed denied lines (RV-282) is closed. CDR candidates: none.
