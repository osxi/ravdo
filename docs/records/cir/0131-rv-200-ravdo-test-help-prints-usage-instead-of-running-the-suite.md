---
id: doc-cir-131
title: 'CIR-0131: RV-200: ravdo test --help prints usage instead of running the suite'
type: other
created_date: '2026-11-26'
---

# CIR-0131: RV-200: ravdo test --help prints usage instead of running the suite

Title: RV-200 test help exits before launching the suite

Status: done on worker branch; coordinator integration pending. Tasks: RV-200. Decisions: none.

**Scope / outcome.** `ravdo test --help` and `ravdo test -h` display test usage and exit zero without invoking a test module.

**Changes.** Added a dedicated built-in test handler, CLI regression coverage, and an Unreleased changelog entry. No configuration keys changed.

**Verification.** Worker: codex gpt-6.1-sol medium. RED captured the synthetic suite starting and missing-suite help failing. The full dispatcher/check suites passed (2 modules). Both help forms were also observed directly. Final fast check result is recorded in Verification above. Repository-wide full check awaits the coordinator.

**Deviations.** Recognize help anywhere in test arguments; preserve normal passthrough behavior and override precedence.

**Discoveries and limits.** Forwarding help to the project runner allowed this repository's runner to ignore it and start tests. Handling help before passthrough prevents that behavior. An explicit project command override retains ownership of its arguments.

**Follow-ups.** None.

### Implementation notes (worker)
Reachable from a fresh start: `.ravdo/ravdo test --help` (or `-h`).

## Integration notes (coordinator)
Diff reviewed; CDR candidates: none. Merged by hand (the human's uncommitted Groma edits in the main checkout); coordinator ran `test --help` (exit 0, usage) and check --full green (308s).
