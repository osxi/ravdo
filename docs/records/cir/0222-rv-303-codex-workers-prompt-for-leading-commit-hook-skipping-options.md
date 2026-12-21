---
id: doc-cir-222
title: 'CIR-0222: RV-303: Codex workers prompt for leading commit hook-skipping options'
type: other
created_date: '2026-12-20'
---

# CIR-0222: RV-303: Codex workers prompt for leading commit hook-skipping options

Title: RV-303: Codex workers prompt for leading commit hook-skipping options.

Status: completed worker slice; coordinator integration pending. Task: RV-303. Decision: CDR-0021. Prior evidence: CIR-0206 and CIR-0213.

Scope / outcome: shipped Codex rules now prompt for `git commit --no-verify -m x` and `git commit -n -m x`. Ordinary commits remain allowed. Later hook-skipping options, abbreviated long options, and short clusters can still run unprompted because the rules match argument prefixes, not Git option semantics.

Changes: worker rules, real execpolicy regression tests, worker approvals reference, and changelog.

Verification: captured two failing execpolicy assertions before the rule change; the full worker module then passed. Final fast check: `All checks passed. (682s)`. Broad full check timed out in its test job at 900 seconds; coordinator full verification remains open.

Limits: no live interactive approval pane, macOS, or other Codex versions tested. Existing worker copies do not refresh automatically.

Follow-ups: none; documented limitations satisfy the scoped criterion.

## Implementation notes (worker)

## Integration notes (coordinator)
