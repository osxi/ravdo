---
id: decision-cdr-33
title: 'CDR-0033: check runs format_check and lint in a first runner call'
date: '2026-12-22'
status: accepted
---

# CDR-0033: check runs format_check and lint in a first runner call

Status: accepted

**Context.** RV-338: `check` should stop before the slow tests when formatting or lint fails, but `format` rewrites files and exits 0, so it cannot be a gate.
**Decision.** A new optional key, `[commands] format_check`, names a command that fails on unformatted files. `check` calls the runner once for format and lint, and a second time for the other jobs only when those pass.
**Consequences.** A runner executable may be called twice in one check. No bundled preset sets the key yet (RV-353). Alternatives not taken: assume a `format --check` convention (tool-specific), or add a field to the runner protocol (breaks outside runners).
**Links.** RV-338, CIR-0249, RV-353
**Acceptance.** Accepted as built by the human 2026-12-22 (interactive decision after merge).
**Update 2026-12-23 (RV-382).** One exception to stopping early: a privacy scan finding no longer ends `check` at once. The other steps and jobs run and report, then the check fails. A format or lint failure still stops the other jobs.
