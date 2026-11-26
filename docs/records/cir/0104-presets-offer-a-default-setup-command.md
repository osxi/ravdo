---
id: doc-cir-104
title: 'CIR-0104: Presets offer a default setup command'
type: other
created_date: '2026-11-25'
---

# CIR-0104: Presets offer a default setup command

Status: done 2026-11-25 · Tasks: RV-120 · Decisions: CDR-0007 (proposed) · Commits: 3dae98a

**Scope / outcome.** New projects on the python, node, rust or go preset get a default
`[commands].setup`, so `ravdo setup` works without hand-writing it. generic and godot leave it
unset.

**Changes** (significant only). Four preset TOML files, python-tool and node-tool `setup`,
`presets.OPTIONAL_KEYS`, presets.md, CHANGELOG, tests/test_preset_setup.py.

**Verification** RED then GREEN; nearby suites full; fast check passed (281s). Real npm and pip
run by hand. Not verified: uv, cargo, go, pnpm, yarn, bun, conda.

**Deviations.** setup stays out of config.DEFAULTS; python refuses to install outside a virtual
environment; node runs a non-frozen install.

**Discoveries and limits.** Presets could not set `commands.setup` before this change. Existing
projects do not get the default.

**Follow-ups** (task ids). RV-171, RV-172.

## Implementation notes (worker)

## Integration notes (coordinator)
