---
id: doc-cir-119
title: 'CIR-0119: RV-185: frozen setup install when a lockfile exists'
type: other
created_date: '2026-11-26'
---

# CIR-0119: RV-185: frozen setup install when a lockfile exists

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-26 · Tasks: RV-185 · Decisions: CDR-0007, CDR-0008 · Commits: 7f46bfc

**Scope / outcome.** Node and Rails preset setup is frozen when a lockfile exists and plain
otherwise, implementing the amended CDR-0007.

**Changes.** `node-tool setup` frozen per manager (yarn flag from the running version);
`rails-tool setup` added and made the Rails preset's default; docs and CHANGELOG.

**Verification.** RED: three preset modules failed under `test --full`. GREEN:
`66 modules (full, 4 jobs) in 328.0s: OK`. Fast `check --jobs 4`: `All checks passed.` Real runs
with npm, pnpm, bun, yarn classic and berry, and a fresh Rails 8.1 app: current lockfiles
unchanged, stale ones fail unchanged. Not verified: macOS, yarn 2 and 3, `bun.lockb`, workspaces.

**Deviations.** Yarn detection by binary; local `.bundle/config` can override frozen mode.

**Discoveries and limits.** Classic yarn silently ignores `--immutable`.

**Follow-ups.** PRE-021, PRE-022 (to be filed by the coordinator).

## Implementation notes (worker)

## Integration notes (coordinator)
