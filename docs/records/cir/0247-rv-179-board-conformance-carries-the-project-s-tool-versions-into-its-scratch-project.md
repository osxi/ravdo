---
id: doc-cir-247
title: 'CIR-0247: RV-179: board conformance carries the project''s .tool-versions into its scratch project'
type: other
created_date: '2026-12-22'
---

# CIR-0247: RV-179: board conformance carries the project's .tool-versions into its scratch project

Status: done 2026-12-22 · Tasks: RV-179 · Decisions: ADR-0006, ADR-0007 · Commits: 9b3bfaa

**Scope / outcome.** `ravdo board conformance` copies the project's `.tool-versions` into its scratch project, so the bundled `backlog-md` backend finds Node under asdf (RV-179).

**Cause.** The suite runs `npx` with the temp scratch project as working directory, where asdf's upward search never reaches the project's file.

**Changes.** `board_conformance.run()`, its tests, `plugins.md` and the changelog.

**Verification** RED then GREEN with a fake asdf-style shim and with the real command; `test --full` (72 modules OK) and `check --jobs 4` (All checks passed) ran. Not verified: mise, macOS, Windows.

**Deviations.** The whole `.tool-versions` is copied, not only the Node line; the new tests are full-only.

**Follow-ups** (task ids). None.

**Discoveries and limits.** The `npx (Node.js) is required` flake seen by RV-99's worker is not this cause: it means `npx` was not on PATH. `test_task_fields` depends on `npx` being there. Only the project root's `.tool-versions` is carried over.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (8bac31a): `check --full` `All checks passed. (336s)`, pushed, hosted CI
passed. Worker claude sonnet medium, first pass. The occasional `npx (Node.js) is required` failure of
`test_task_fields` is a different, still unexplained cause: `npx` was missing from PATH. No CDR
candidates, no follow-ups. Not verified: mise, macOS.
