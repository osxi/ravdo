---
id: doc-cir-175
title: 'CIR-0175: RV-264: Codex workers prompt before changelog acceptance'
type: other
created_date: '2026-11-29'
---

# CIR-0175: RV-264: Codex workers prompt before changelog acceptance

**Scope / outcome.** Shipped Codex worker rules require approval for both relative spellings of ravdo changelog, so the broad ravdo allow rule cannot silently authorize acceptance of a released correction.

**Changes.** Added a prompt rule, actual execpolicy regression checks that skip when Codex is absent, worker README guidance, and an Unreleased changelog entry.

**Verification.** Six failing execpolicy subtests captured RED. Full worker suite passed GREEN. Full repository check: `All checks passed. (404s)`. Privacy scan clean. Format left 161 files unchanged. Final fast check: `All checks passed. (345s)`.

**Deviations.** One rule covers both command spellings; the whole changelog subcommand prompts consistently with the existing policy.

**Discoveries and limits.** Prompt rules override broad allows in the actual Codex evaluator. Existing workers retain their copied rules. This guards the command and does not prevent direct edits to the changelog acceptance record, as CIR-0169 already notes.

**Follow-ups.** None.

## Implementation notes (worker)

## Integration notes (coordinator)
