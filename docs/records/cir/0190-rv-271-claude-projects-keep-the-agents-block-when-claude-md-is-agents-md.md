---
id: doc-cir-190
title: 'CIR-0190: RV-271: Claude projects keep the agents block when CLAUDE.md is AGENTS.md'
type: other
created_date: '2026-12-05'
---

# CIR-0190: RV-271: Claude projects keep the agents block when CLAUDE.md is AGENTS.md

Worker: codex gpt-6.1-sol medium.

Status: done 2026-12-05 · Tasks: RV-271 · Decisions: none · Commits: 6e236a5

**Scope / outcome.** Init, upgrade and `upgrade --sync-agents` keep the AGENTS.md working agreements when CLAUDE.md is the same file (either symlink direction or a hard link); before, the Claude block overwrote them. Refreshing also repairs a block replaced earlier.

**Changes** (significant only). `init.apply_blocks`: skip the CLAUDE.md upsert when it is the same file as AGENTS.md. Nine regression cases in `test_install.py` and `test_upgrade.py`; README, CHANGELOG.

**Verification** RED: nine new cases failed. GREEN: four modules under `test --full` OK (340.2s); worker `check --jobs 4`: `All checks passed. (402s)`. Not verified: Windows, macOS, remote release fetching.

**Deviations.** Covers both symlink directions and hard links, following CIR-0174.

**Discoveries and limits.** None.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: any claude project whose CLAUDE.md links to AGENTS.md gets the fix on its next init or upgrade.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Hosted CI passed. CDR candidates: none.
