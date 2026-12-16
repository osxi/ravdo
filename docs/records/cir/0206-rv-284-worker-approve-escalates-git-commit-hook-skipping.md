---
id: doc-cir-206
title: 'CIR-0206: RV-284: worker approve escalates git commit hook skipping'
type: other
created_date: '2026-12-16'
---

# CIR-0206: RV-284: worker approve escalates git commit hook skipping

Worker: claude sonnet high.

Status: done 2026-12-16 · Tasks: RV-284 · Decisions: CDR-0021 · Commits: f35f7dd

**Scope / outcome.** `git commit -n -m x` and `git commit --no-verify -m x` escalate in `worker approve`. The shipped Claude settings ask before the long spellings, so those lines reach the policy.

**Changes** (significant only). `approvals.py` hook-skipping reason; shipped Claude settings `ask` rules; tests in `test_approvals.py` and `test_worker.py`; `worker-approvals.md`; CHANGELOG.

**Verification** RED: 11 failures in `test_approvals`, 2 in `test_worker`. GREEN under `test --full`. git 2.47.3 probe: `-n`, `--no-verify`, `--no-verif` and `--no-veri` skip `pre-commit` and `commit-msg`. Sweep: none of the 258 commits made by allowed lines skipped `pre-commit`. Differential: 432 changes, all allow to escalate. Worker `check --jobs 4`: `All checks passed.`; coordinator `check --full` green at merge. Not verified: a live Claude pane with the new rule, other git versions, macOS.

**Deviations.** Changed the shipped Claude settings, which the criterion does not name (accepted by the human). The existing allowed case `-asniozq` moved to the escalating cases.

**Discoveries and limits.** Short `-n` and the Codex rules do not prompt (RV-288, RV-303).

**Follow-ups** (task ids). RV-303; `-n` added to RV-288.

## Implementation notes (worker)

Reachable: `worker approve` and `worker watch` use this policy by default; installed projects get the settings on `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. CDR-0021 accepted by the human.
