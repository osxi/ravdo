---
id: doc-cir-91
title: 'CIR-0091: ravdo followups files a handoff''s Follow-ups as tasks'
type: other
created_date: '2026-11-25'
---

# CIR-0091: ravdo followups files a handoff's Follow-ups as tasks

Status: done 2026-11-25 · Tasks: RV-140 · Decisions: none · Commits: 2641b46, d87bfda

**Scope / outcome.** `ravdo followups <handoff> [--dry-run]` files one board task per bullet in the handoff's `## Follow-ups` (`- [PRC-040] Title | criterion: ... | milestone: m-4 | labels: ...`), through the board backend's `create` verb. Validation is all or nothing: a missing roadmap id, criterion or known milestone, an unknown field, or a used roadmap id files nothing and exits 1. "None." files nothing and exits 0.

**Changes** (significant only). framework/lib/ravdo/followups.py (new, reuses `brief.handoff_section` from RV-139), dispatch.py and cli.py usage, framework/templates/handoff.md, integration.md step 10, automation-audit.md, tests/test_followups.py.

**Verification** RED: ImportError. GREEN on test_followups and the touched suites under `--full`. Worker `check --jobs 4`: All checks passed (115s). `worker finish`: `check --full` passed. Coordinator filed this slice's follow-ups RV-164 and RV-165 with the command on the real Backlog.md board (dry run, then file).

**Deviations.** The task set no bullet format; the worker chose the pipe-separated one and makes the worker pick the roadmap id. Refusal is atomic so a rerun never half-files.

**Discoveries and limits.** Filed tasks get no type and an empty description; the coordinator added both by hand (RV-165). Free-text Follow-ups in older handoffs are not parsed (RV-164). Two parallel workers can pick the same roadmap id; the second filing refuses it.

**Follow-ups** (task ids). RV-164, RV-165.

## Implementation notes (worker)

Worker: claude sonnet effort medium (batch 2026-11-25, wave 2).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, `ravdo followups reports/<handoff>.md`, in `ravdo help` and integration.md step 10.
