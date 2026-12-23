---
id: doc-cir-255
title: 'CIR-0255: RV-354: cancel and timeout kill own-session children on macOS'
type: other
created_date: '2026-12-23'
---

# CIR-0255: RV-354: cancel and timeout kill own-session children on macOS

**RV-354: cancel and timeout kill own-session children on macOS**

Status: done · Tasks: RV-354 · Decisions: none

**Scope / outcome.** Without `/proc`, `check` now lists processes with `ps`, so cancel and timeout
reach a job's own-session child and `check conformance` sees whether a timed-out child lives.

**Changes.** `check_runner.py` (`processes`, `descendants`, `Job.kill`), `check_conformance.py`
(`alive`), `tests/test_check_runner.py`, `checks.md`, changelog.

**Verification.** RED then GREEN with `/proc` forced off on Linux; full suite and fast check passed.
Real macOS rests on hosted CI.

**Deviations.** Start times are rechecked before signaling; a zombie counts as exited.

**Discoveries and limits.** A child whose parent exited before the snapshot is still missed
(Known limitations in `checks.md`).

**Follow-ups** (task ids). None.

## Implementation notes (worker)

## Integration notes (coordinator)

**Integration.** Merged as 6c385ee (claude sonnet high, no corrections). `check --full`: All checks passed (557s, on 2 of 4 CPUs). Hosted CI passed, macOS 3.14 included, which ran the `ps` path on a real Mac. In conformance a zombie counts as exited and a system that cannot list processes counts the child as alive: a tightening, so it is recorded here and not as a CDR.
