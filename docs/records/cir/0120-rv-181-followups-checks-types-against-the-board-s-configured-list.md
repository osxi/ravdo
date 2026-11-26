---
id: doc-cir-120
title: 'CIR-0120: RV-181: followups checks types against the board''s configured list'
type: other
created_date: '2026-11-26'
---

# CIR-0120: RV-181: followups checks types against the board's configured list

Worker: codex gpt-6.1-sol medium (provider, model, effort).


Status: done 2026-11-26. Tasks: RV-181. Decisions: none referenced; optional verb candidate above. Commit: see Commit section.

**Scope / outcome.** Followups validates every item using the configured board type list before creating tasks. Configured custom types work; an unconfigured type prevents partial filing.

**Changes.** Optional types discovery in the board protocol, Backlog.md CLI-backed discovery, preflight validation, regression tests, and protocol/changelog documentation.

**Verification.** RED captured; relevant full suites pass, real CLI preview passes, and final fast-check result is recorded above. Whole-project full check remains the coordinator gate.

**Deviations.** Optional discovery preserves existing backends and keeps configuration parsing in the board implementation.

**Discoveries and limits.** Backlog.md's config getter already reports configured types; no YAML dependency is necessary. Legacy backends without discovery retain six defaults. Users reach the behavior through the existing followups command after installation or upgrade.

**Follow-ups.** None.

### Implementation notes (worker)
Regression tests exercise a reduced and extended type list, empty configuration, dry-run parity, and discovery failures. No user board entries were created.

### Integration notes (coordinator)
Assign the CIR number, review the protocol candidate, run the full merge gate, and update RV-181.

## Implementation notes (worker)

## Integration notes (coordinator)
