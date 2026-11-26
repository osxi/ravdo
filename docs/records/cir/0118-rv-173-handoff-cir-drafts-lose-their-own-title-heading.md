---
id: doc-cir-118
title: 'CIR-0118: RV-173: handoff CIR drafts lose their own title heading'
type: other
created_date: '2026-11-26'
---

# CIR-0118: RV-173: handoff CIR drafts lose their own title heading

Worker: codex gpt-6.1-sol medium (provider, model, effort).

Status: done 2026-11-26 · Tasks: RV-173 · Decisions: none

**Scope / outcome.** CIRs seeded from handoffs drop the draft's initial title heading so the generated record has only its allocated numbered title.

**Changes.** Normalize the extracted handoff draft, add a CLI regression preserving fenced headings and subsequent sections, and document the behavior.

**Verification.** Regression RED captured. Both affected full suites passed: `2 modules (full, 4 jobs) in 193.8s: OK`. Final `check --jobs 4`: All checks passed. (427s); privacy scan clean. Synthetic CLI record generated and inspected.

**Deviations.** Normalize before store dispatch to keep the change independent of the selected store.

**Discoveries and limits.** Only the initial `# ` heading is removed; draft content remains intact.

**Follow-ups.** None.

## Implementation notes (worker)

## Integration notes (coordinator)
