---
id: doc-cir-176
title: 'CIR-0176: RV-266: upgrade names the index repair after its commit'
type: other
created_date: '2026-11-29'
---

# CIR-0176: RV-266: upgrade names the index repair after its commit

Worker: codex gpt-6.1-sol medium.

Status: done 2026-11-29 · Tasks: RV-266 · Decisions: None · Commits: 5ce8714

**Scope / outcome.** Upgrade, including `--sync-agents`, keeps a completed commit when the real index update fails and prints a command that brings only the committed paths up to date. Other staged changes stay staged. If the path list cannot be written, the original failure remains reported.

**Changes.** Shared repair reporting in `install.py`; commit wrapper in `upgrade.py`; four CLI regression tests; README and changelog.

**Verification.** Clean RED: three expected failures. GREEN: full install and upgrade suites, `2 modules (full, 2 jobs) in 110.0s: OK`. Worker check: `All checks passed. (357s)`. Privacy scan clean. Repository-wide full check remains the coordinator's merge gate.

**Deviations.** Uses the existing saved path list and user-run repair rather than automatically retrying a locked index.

**Discoveries and limits.** No new decisions. Signal handling and platform-specific behavior were not expanded.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable by a normal `.ravdo/ravdo upgrade` or `upgrade --sync-agents` with a release holding this change; the guidance appears only when a failure follows the commit. No setup needed.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (415s); pushed. Hosted CI passed. No CDR candidate. A stop by a signal is RV-262's scope.
