---
id: doc-cir-249
title: 'CIR-0249: RV-338: check fails fast, shares CPUs and caps the suite time'
type: other
created_date: '2026-12-22'
---

# CIR-0249: RV-338: check fails fast, shares CPUs and caps the suite time

Title: RV-338: check fails fast, shares CPUs and caps the suite time

Status: done 2026-12-22 · Tasks: RV-338 · Decisions: ADR-0007, CDR-0030

**Scope / outcome.** `check` stops at a format or lint failure, concurrent checks split the CPUs, and ravdo caps its suite at 120s fast and 300s full.

**Changes.** Two-stage jobs with `[commands] format_check`; `flock` CPU shares; `[check.suite_limit]`.

**Verification.** RED then GREEN; see the handoff. Not verified: three live workers, macOS, hosted CI.

**Deviations.** Rounded-up split with no waiting; narrow or contended runs are not judged.

**Discoveries and limits.** Tests that clear `RAVDO_*` must set the share off again. The suite on 2 jobs takes 140s, over the 120s limit, so shared runs rely on the excuse. See Known limitations in `checks.md`.

**Follow-ups** PRE-052 (proposed).

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (f7f8ebf): `check --full` passed, pushed, hosted CI passed. Worker claude
sonnet high, first pass. The three CDR candidates are
CDR-0031, 0032 and 0033, accepted by the human on 2026-12-22.
RV-353 is PRE-052.
