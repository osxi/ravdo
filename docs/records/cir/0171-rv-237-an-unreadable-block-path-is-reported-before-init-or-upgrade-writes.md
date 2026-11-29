---
id: doc-cir-171
title: 'CIR-0171: RV-237: an unreadable block path is reported before init or upgrade writes'
type: other
created_date: '2026-11-28'
---

# CIR-0171: RV-237: an unreadable block path is reported before init or upgrade writes

Worker: codex gpt-6.1-sol medium.

Status: completed worker slice; coordinator review pending. Task: RV-237. Decisions: None.

**Scope / outcome.** A directory or unreadable file at AGENTS.md (or another applicable text
block path) now produces a named refusal with exit 1 before init or upgrade writes. Previously
a directory escaped preflight and raised after writes, while a denied read escaped as an OSError.

**Changes.** Shared block preflight in init.py; install and upgrade callers; regressions across
three suites; CHANGELOG. Existing non-UTF-8 diagnostics and agent file selection remain.

**Verification.** RED captured across all three affected full suites; GREEN: all three full suites
passed (73.0s). Full check: `All checks passed. (359s)`; final fast check:
`All checks passed. (439s)`; privacy clean.
Directory regressions run the real CLI. Permission failures use a deterministic denied read.
Not verified: real OS permission denial, Windows, macOS, interactive init, URL fetch.

**Discoveries and limits.** The preflight is before writes; it does not make filesystem reads and
later writes atomic against an external concurrent change. No new follow-ups.

## Implementation notes (worker)

Yes. Normal `init`, `init --self`, and release `upgrade` use the shared preflight. Init refuses
before creating a repository; upgrade keeps its framework, lock, project bytes, and HEAD.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. The finish was stopped while it waited on the hosted run (red on the self-hosted runner for missing Node, fixed in f164266), then the board was closed by hand. No CDR candidate.
