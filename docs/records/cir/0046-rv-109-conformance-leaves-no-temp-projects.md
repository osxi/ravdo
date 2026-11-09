---
id: doc-cir-46
title: 'CIR-0046: RV-109 Conformance leaves no temp projects'
type: other
created_date: '2026-11-08'
---

# CIR-0046: RV-109 Conformance leaves no temp projects

Status: done 2026-11-08 · Tasks: RV-109 · Decisions: none · Commits: merge of feat/rv-109-conformance-temp

**Scope / outcome.** `ravdo command conformance` leaves no `ravdo-conformance-*` entries in TMPDIR: `run()` points `tempfile.tempdir` at one private directory for its whole run and removes it, even when a check fails.

**Changes** (significant only). framework/lib/ravdo/command_conformance.py (`contained_temp()`); tests/test_command_conformance.py (setUpModule/contain_temp removed; two leak tests).

**Verification** RED: 28 leaked entries per run before the fix. GREEN: worker test --full green (66.6s, 4 jobs), check green; `worker finish` check --full green (44s), then pushed.

**Deviations.** Patched `tempfile.tempdir` inside `run()` instead of threading a base directory through every closure.

**Discoveries and limits.** `tempfile.tempdir` is process-global; fine while the suite is single-threaded per module. `scratch()` called outside `run()` still uses the ambient temp dir.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet high; accepted first pass.

## Integration notes (coordinator)

CDR candidates: none.
