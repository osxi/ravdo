---
id: doc-cir-15
title: 'CIR-0015: RV-63: project command adapter conformance'
type: other
created_date: '2026-10-31'
---

# CIR-0015: RV-63: project command adapter conformance

Status: done 2026-10-31 · Tasks: RV-63 · Decisions: ADR-0005, ADR-0007 · Commits: see the Merge RV-63 commit (dc3c228)

Provider and model: claude sonnet default.

**Scope / outcome.** Test/format commands get a reusable conformance suite (`ravdo command conformance`) and a documented boundary with check. **Changes.** command_conformance.py, `command` builtin, tests, adapters.md/plugins.md. **Verification.** check All checks passed. **Deviations.** See above. **Follow-ups.** RAVDO_JOBS for check jobs; doctor hint.

## Integration notes (coordinator)

Full check passed (103s); privacy scan clean. Decision recorded: check jobs do not go through test/format dispatch, so [commands.override] never changes check.
