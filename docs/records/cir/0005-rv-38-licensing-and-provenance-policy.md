---
id: doc-cir-5
title: 'CIR-0005: RV-38: licensing and provenance policy'
type: other
created_date: '2026-10-30'
---

# CIR-0005: RV-38: licensing and provenance policy

Status: done 2026-10-31 · Tasks: RV-38 · Decisions: none · Commits: see the Merge RV-38 commit

**Scope / outcome.** Provider claude, model sonnet (standard tier), effort medium. A licensing policy page (licensing.md), a credits convention, an optional TOML registry of third-party files (path, source, author, license, date, modification, sha256) and a `licensing` check step. The step is off unless `[licensing] check = true`; mode and allowlist come from config.

**Changes** (significant only). New licensing.py and licensing.md; `[licensing]` gains check, registry, credits and third_party; one conditional step in check.py.

**Verification** Worker: RED on import, `check --jobs 4` All checks passed, 134 tests. Coordinator: `check --full --jobs 4` after the merge, All checks passed. Not verified: a real installed project; how licensing.md reads to a human.

**Deviations.** Added the `check` switch (the task did not say how to enable it). `mode` (open or closed) is validated only; both share the allowlist. Registry is TOML; license match is case-insensitive. The check is not enabled in ravdo's own ravdo.toml (no third-party files here).

**Discoveries and limits.** Real license identification is out of scope.

**Follow-ups** (task ids). RV-54 (install questions), RV-55 (licensing add helper), RV-56 (presets contribute findings).

## Implementation notes (worker)

See the handoff summary in Changes and Deviations above.

## Integration notes (coordinator)

Merged with --no-ff, `check --full` green, telemetry harvested before the worktree was removed.
