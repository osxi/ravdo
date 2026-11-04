---
id: doc-cir-36
title: 'CIR-0036: RV-16 preset mechanism and generic preset'
type: other
created_date: '2026-11-04'
---

# CIR-0036: RV-16 preset mechanism and generic preset

Status: done 2026-11-04 · Tasks: RV-16 · Decisions: None · Commits: merge of feat/rv-16-presets

**Scope / outcome.** `ravdo init` merges a preset into ravdo.toml; `--preset` takes a bundled name or a file path, and the generic preset is the default. Merge order is baseline, then preset, then answers. A bad preset is refused before anything is written. Doctor lists the bundled presets.

**Changes** (significant only). presets.py and tomlwrite.py (new), presets/generic.toml, install.py (`--preset`, composed config), init.py (preset rules appended to a new AGENTS.md only), doctor.py, presets.md, adapters.md, test_presets.py (23 tests).

**Verification** check --full green (43s) after merge. Not verified: interactive prompting (flag only, no prompt). Worker: claude sonnet high.

**Deviations.** Presets may not set keys init always answers (`project.*`, `board.backend`, `policy.base_branch`, `policy.push_after_integrate`, `licensing.mode`, `ravdo.*`); they are refused. ravdo.toml is now rendered by a small writer, so output is equivalent but generated, with a `# Preset:` header line. `gate_wording` has no consumer yet. No `config.DEFAULTS` change, so no migration.

**Discoveries and limits.** With no stack presets, selection falls back to generic with a stderr note; RV-73 owns stack selection. The worker again borrowed a stale ruff from /tmp/rv96-tools (RV-114).

**Follow-ups** (task ids). RV-67 and the stack presets (RV-17 to RV-21) already exist.

## Implementation notes (worker)

## Integration notes (coordinator)

Task-file merge conflict resolved by keeping the worker frontmatter.
