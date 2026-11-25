---
id: doc-cir-86
title: 'CIR-0086: integration.md accepted values match telemetry outcome'
type: other
created_date: '2026-11-25'
---

# CIR-0086: integration.md accepted values match telemetry outcome

Status: done 2026-11-25 · Tasks: RV-144 · Decisions: CDR-0006 (proposed) · Commits: b7f2031, f0d2631

**Scope / outcome.** integration.md step 6 now gives `accepted` as true or false, the values `telemetry outcome` accepts; first pass is `accepted` true with `corrections` 0. A docs test ties the doc to `harvest.SIGNALS["accepted"]` being a bool.

**Changes** (significant only). framework/docs/process/integration.md; tests/test_process_docs.py.

**Verification** RED on the new docs test (`'true or false' not found`), then GREEN on the process-docs suite, fast and full. Worker `check --jobs 4`: All checks passed (290s). Coordinator `check --full` after merge: All checks passed (291s). Not verified: a live `telemetry outcome` write against a real store beyond this slice's own close-out.

**Deviations.** The task's 2026-11-12 note chose an enum (`first_pass`, `after_rework`, `rejected`) to be implemented in RV-82; RV-82 kept the bool everywhere. The worker made the doc follow the code, as the slice notes allowed. That reverses the note, so CDR-0006 is proposed and RV-144 carries review-debt for the human.

**Discoveries and limits.** CIRs 0063, 0065 and 0077 mention the enum as pending; they are historical and stay unchanged. The coordinator shell needs the asdf shims on PATH for `format` to find ruff.

**Follow-ups** (task ids). None; if the human picks the enum, supersede CDR-0006 with its own slice.

## Implementation notes (worker)

Worker: claude haiku effort medium (batch 2026-11-25, wave 1).

## Integration notes (coordinator)

CDR candidates: one, recorded as CDR-0006 (proposed). Corrections: 0. Reachable: yes, a coordinator following step 6 runs `telemetry outcome <ID> accepted true`.
