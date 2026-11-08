---
id: doc-cir-39
title: 'CIR-0039: RV-21 Rust and Go presets'
type: other
created_date: '2026-11-08'
---

# CIR-0039: RV-21 Rust and Go presets

Status: done 2026-11-08 · Tasks: RV-21 · Decisions: None · Commits: merge of feat/rv-21-rust-go-presets

**Scope / outcome.** `ravdo init` in a project with Cargo.toml or go.mod selects the new rust or go preset and wires format, lint and test (cargo fmt/clippy/test; gofmt/go vet/go test).

**Changes** (significant only). framework/presets/rust.toml and go.toml, fixtures under tests/fixtures/presets/, test_rust_go_presets.py. test_presets.py's generic-fallback case now uses the unbundled node stack; test_doctor_backends.py pins preset discovery to generic.

**Verification** RED then GREEN on the fixture installs; check --full green (47s) after merge, with TMPDIR set to a non-symlinked folder until RV-118 lands. Not verified: the Rust and Go toolchains were not run. Worker: codex gpt-6.1-sol medium; accepted first pass.

**Deviations.** None in scope.

**Discoveries and limits.** The worker saw Apple's `xcrun_db` cache files trip the temp-leak detector when TMPDIR was /private/tmp. The fallback test must move off node when RV-20 adds a Node preset.

**Follow-ups** (task ids). None new; RV-118 covers the macOS temp folder.

## Implementation notes (worker)

No cli.py or doctor.py changes; no dependencies.

## Integration notes (coordinator)

CDR candidates: none (routine preset defaults). Closing out exposed three Herdr 0.9.5 changes (no `agent exit`, no workspace paths, workspace id before `--group`); fixed on main in a3ea48f and ea534c5.
