---
id: decision-cdr-2
title: 'CDR-0002: Preset selector and the recorded preset'
date: '2026-11-08'
status: accepted
---

# CDR-0002: Preset selector and the recorded preset

Status: accepted

**Context.** ADR-0007 gives every swappable part one adapter contract and leaves the selector and seam names to the task that implements each one. RV-67 implemented presets and had to choose how `init --preset` resolves a preset and where the chosen preset is recorded for doctor.

**Decision.** The seam is `preset`, with the verbs `capabilities` (a required, nonempty `presets` list whose first entry is the default) and `describe {name}` -> `{preset, config}`. One bundled adapter, `ravdo-preset-toml`, serves every `presets/*.toml`, so new stack presets stay data files. A `.toml` path is data and any other path is an executable. A name resolves to the project's `.ravdo-plugins/ravdo-preset-<name>` first, then the bundled TOML, then PATH, with no fallback. The preset init used is recorded in the `# Preset: <name>` header comment of ravdo.toml (a name, never a path), not in a config key.

**Consequences.** No config shape change and no migration. A project plugin can shadow a bundled preset name. An adapter selected by path always gives its default preset. Deleting the header comment makes doctor say "none recorded". A TOML preset's file stem must be a simple name (`./My Widgets.toml` without `[preset] name` is now refused). Alternatives considered: one executable per bundled preset; `describe {}` with one preset per adapter; bundled names before project plugins; a `[project] preset` key (needs a migration) or the lock file as the record.

**Links.** ADR-0007, RV-67, CIR for RV-67, tests/test_preset_profile.py (SelectionTest, DoctorTest), framework/docs/process/presets.md.

**Acceptance.** Proposed by the coordinator 2026-11-08 at RV-67 integration. Accepted by the human 2026-11-24 (coordinator prompt, after the v0.2.0 release that ships it). Follow-ups: none.
