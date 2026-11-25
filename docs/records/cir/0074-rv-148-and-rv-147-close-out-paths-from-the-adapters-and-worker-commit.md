---
id: doc-cir-74
title: 'CIR-0074: RV-148 and RV-147 Close-out paths from the adapters and worker commit'
type: other
created_date: '2026-11-24'
---

# CIR-0074: RV-148 and RV-147 Close-out paths from the adapters and worker commit

Status: done 2026-11-24 · Tasks: RV-148, RV-147 · Decisions: CDR-0004 (proposed), ADR-0007 · Commits: ebb0193

**Scope / outcome.** `worker finish` and `close` commit the paths the board and records adapters advertise through an optional `paths` capability; an adapter without one falls back to `backlog` or `docs/records`. The paths are resolved before the merge, so a missing adapter or an unsafe path stops the command before anything changes, and an empty pathspec no longer means the whole tree. The new `worker commit <ID>` commits the CIR, criteria and Done edits made after the close-out, and fails (naming the files) when anything else is left uncommitted.

**Changes** (significant only). framework/lib/ravdo/worker_finish.py (`board_paths`, `commit_board(paths, message)`, `commit`), worker.py and cli.py (verb and usage), board_backend.py and records_store.py (`paths` type), backlog_md.py and markdown_records.py (advertise defaults), plugins.md, records.md, integration.md, automation-audit.md, CHANGELOG, tests/test_worker_finish.py (11 new tests).

**Verification** RED: 12 new tests failed first. GREEN: `test --full` of five nearby suites OK (112s). Worker `check --jobs 4`: All checks passed (376s). Coordinator `worker finish` `check --full`: All checks passed (94s). The coordinator used `worker commit RV-148` for this close-out (its first live run). Not verified: a BYO adapter that advertises `paths` running its conformance suite.

**Deviations.** The fallback is per adapter. `worker commit` exits 1 when files outside the paths stay dirty, after committing the board edits. Both tasks are in one commit because they share worker_finish.py.

**Discoveries and limits.** The `left for you` line of this finish still printed the old text: finish runs the code loaded before its own merge.

**Follow-ups** (task ids). RV-151 (cli-bridge and SDK boards advertise paths), RV-152 (conformance checks declared paths).

## Implementation notes (worker)

Worker: claude opus effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: CDR-0004 proposed; awaiting the human. Reachable: yes, every `worker finish`, `close` and `commit` from the main checkout; integration.md step 12 documents `worker commit`.
