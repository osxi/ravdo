---
id: doc-cir-3
title: 'CIR-0003: Command dispatch seam'
type: other
created_date: '2026-10-30'
---

# CIR-0003: Command dispatch seam

Status: done 2026-10-30 · Tasks: RV-28 · Decisions: ADR-0005 · Commits: 4774dfa, e1cc124, 9f281d9

**Scope / outcome.** Provider claude, model opus (strong tier), effort medium. Every command goes through one dispatch table: [commands.override], built-in, project plugin dir, bundled plugins, PATH. `ravdo config --json` added; doctor lists protocol, plugins and overrides.

**Changes** (significant only). New dispatch.py, plugins.py, doctor.py and plugins.md; cli.py shrank to 62 lines; config gains protocol, plugins.dir and commands.override defaults.

**Verification** `.ravdo/ravdo check --full`: All checks passed (97 tests). Not verified: Windows; a real bundled plugin end to end (the folder does not exist yet); signal-death exit mapping (128+N) untested; plugin calls are not timed in telemetry.

**Deviations.** Three modules instead of one to avoid a circular import. cmd_backlog moved into dispatch.py (RV-29 moves it again). Exit codes: 126 not executable, 127 missing override, 128+N signal. Plugins run in the caller's cwd.

**Discoveries and limits.** I removed the worktree before reading the handoff's follow-up list, so follow-ups below come from its Not verified section only.

**Follow-ups** (task ids). Signal-exit test and plugin telemetry timing.

## Implementation notes (worker)

## Integration notes (coordinator)
