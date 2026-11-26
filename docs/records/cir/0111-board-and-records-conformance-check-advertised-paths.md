---
id: doc-cir-111
title: 'CIR-0111: Board and records conformance check advertised paths'
type: other
created_date: '2026-11-25'
---

# CIR-0111: Board and records conformance check advertised paths

Status: done 2026-11-25 · Tasks: RV-152 · Decisions: CDR-0004, ADR-0007 · Commits: bb3d4b9

**Scope / outcome.** Board and records conformance run an `advertised paths` check: each entry of the optional `paths` capability must be project-relative, by the same rule `worker finish` applies. An adapter that lists none still passes.

**Changes** (significant only). adapter_conformance.py (`paths`), board_conformance.py, records_conformance.py, tests/support.py (`advertising` wrapper), test_board_backend.py, test_records_store.py, plugins.md, records.md, adapters.md, CHANGELOG.

**Verification** RED: 7 subtests failed first. GREEN: `test --full` of the nearby suites OK; worker `check --jobs 4`: All checks passed (230s). This covers CIR-0074's unverified case, an adapter advertising `paths` running its conformance suite (synthetic wrappers and the bundled adapters). Not verified: backslash and empty entries at conformance level.

**Deviations.** Separate check rather than part of the shared `first`; empty list accepted.

**Discoveries and limits.** Plain CLI `board conformance` for backlog-md fails under asdf because the scratch project has no `.tool-versions`.

**Follow-ups** (task ids). RV-179.

## Implementation notes (worker)

## Integration notes (coordinator)
