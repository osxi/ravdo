---
id: doc-cir-7
title: 'CIR-0007: RV-29: board backend interface'
type: other
created_date: '2026-10-30'
---

# CIR-0007: RV-29: board backend interface

Status: done 2026-10-31 · Tasks: RV-29 · Decisions: ADR-0006 · Commits: see the Merge RV-29 commit

**Scope / outcome.** Provider claude, model opus (strong tier), effort medium. The board is a backend: `[board] backend` is `backlog-md` (default, bundled, in process), a name (`ravdo-board-<name>` through the plugin lookup) or a path. Fixed verbs over JSON, one subprocess per call for non-default backends. Core computes ready, gates and board checks on a normalized task shape. A conformance suite (`ravdo board conformance`) passes for backlog-md, run against the real Backlog.md 1.53.0 CLI, and for a non-Backlog reference backend.

**Changes** (significant only). New taskshape.py, backlog_md.py (all Backlog.md code), board_backend.py, board_conformance.py and the bundled ravdo-board-backlog-md plugin; board, records, init, doctor, dispatch and telemetry task meta call the backend; the Backlog scaffold templates move to framework/templates/backlog-md/; plugins.md documents the contract.

**Verification** Worker: RED captured; `check --jobs 4` All checks passed (132 tests); `ready` byte-identical to the previous code on this board; conformance 15 of 15. Coordinator: `check --full --jobs 4` after the merge, All checks passed; `board conformance` 15 of 15; doctor clean. Not verified: Windows; a backend found on PATH; init with a non-default backend; a stdin payload through `ravdo board <verb>`.

**Deviations.** Default backend runs in process (the unchanged tests pin in-process seams). backlog_create kept as a re-export. The shape adds archived and draft. Optional init and cli verbs. The reference backend is a test fixture and does not ship (RV-45 is the shipped one). RAVDO_BACKLOG_CLI replaces npx in tests. Backend validate problems join ready's.

**Discoveries and limits.** worker.task_title still uses the Backlog CLI view (RV-8 code merged earlier the same day), so AC 2 has one remainder. `ready` makes three backend calls.

**Follow-ups** (task ids). RV-57 (worker title through the backend), RV-58 (one-call snapshot).

## Implementation notes (worker)

See the handoff summary above.

## Integration notes (coordinator)

Merged with --no-ff after RV-10 and RV-38 with no conflicts; `check --full` green; telemetry harvested before the worktree was removed.
