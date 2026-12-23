---
id: doc-cir-256
title: 'CIR-0256: RV-353: presets set format_check so check stops on unformatted files'
type: other
created_date: '2026-12-23'
---

# CIR-0256: RV-353: presets set format_check so check stops on unformatted files

Title: RV-353: presets set format_check so check stops on unformatted files

Status: done · Tasks: RV-353 · Decisions: CDR-0033

**Scope / outcome.** New projects of the go, godot, node, python and rust presets fail `check` on unformatted files before `test`; rails already did through `lint`.

**Changes.** `format_check` in five presets; a `go-tool` helper; ruff and prettier leave out ravdo's files.

**Verification.** RED then GREEN; affected suites in full; fast check passed. ruff, prettier, cargo fmt and gdformat run for real; gofmt and rubocop not.

**Deviations.** No key for rails. Node infers a check only from plain prettier scripts.

**Discoveries and limits.** A fresh project failed real ruff and prettier on ravdo's own files; fake tools would not have shown it. Limitations in `presets.md`.

**Follow-ups** PRE-053 (proposed).

## Implementation notes (worker)

## Integration notes (coordinator)

**Integration.** Merged as f392cb5 (claude sonnet medium, no corrections). `check --full`: All checks passed (733s, on 2 of 4 CPUs); hosted CI passed. Decision: CDR-0034.
