---
id: doc-cir-99
title: 'CIR-0099: The Codex start cap counts launches from any worktree'
type: other
created_date: '2026-11-25'
---

# CIR-0099: The Codex start cap counts launches from any worktree

Status: done 2026-11-25 · Tasks: RV-136 · Decisions: none · Commits: 6342281, 79f3a04

**Scope / outcome.** `reports/codex-starts.json` now lives in the main checkout, found through the git common dir, so a Codex launch from a linked worktree and one from the main checkout count against the same `policy.codex_starts_per_hour` cap.

**Changes** (significant only). framework/lib/ravdo/worker.py (`starts_path`), tests/test_worker.py.

**Verification** The worker lost its RED output; the coordinator captured it in a temporary worktree with the old worker.py: `[1000000.0] != [1000000.0, 1000000.0]`, 1 failure. Worker `test --full` OK and `check --jobs 4`: All checks passed (266s). `worker finish`: `check --full` passed. Not verified: a live Codex launch from a linked worktree.

**Deviations.** None.

**Discoveries and limits.** A bare repository or a common dir not named `.git` falls back to the launching checkout, as before.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort medium (batch 2026-11-25, wave 5).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, automatic on any Codex `worker launch`.
