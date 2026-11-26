---
id: doc-cir-103
title: 'CIR-0103: A CIR seeded from a handoff starts with its title heading'
type: other
created_date: '2026-11-25'
---

# CIR-0103: A CIR seeded from a handoff starts with its title heading

Status: done 2026-11-25 · Tasks: RV-163 · Decisions: none · Commits: fe7ffac

**Scope / outcome.** CIRs created with `--from-handoff` now include the allocated title heading and trailing worker/coordinator notes headings.

**Changes** (significant only). Added a validated `cir_draft` store create field, bundled store framing, synthetic adapter support, conformance coverage and records documentation. Explicit bodies still round-trip verbatim.

**Verification** RED captured for CLI and both stores; the affected full suites pass. Full test run: 63 modules OK. Generated and inspected a synthetic CIR through the CLI. `check --jobs 4`: All checks passed. (238s); privacy scan clean.

**Deviations.** Used a separate draft field to preserve the raw-body contract.

**Discoveries and limits.** External stores must support the documented draft field for handoff seeding.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

## Integration notes (coordinator)
