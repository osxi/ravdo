---
id: decision-cdr-38
title: 'CDR-0038: A CIR is written only when it holds what a reader cannot find elsewhere'
date: '2026-12-23'
status: accepted
---

# CDR-0038: A CIR is written only when it holds what a reader cannot find elsewhere

Status: accepted

**Context.** Every finished task got a CIR: 259 of them, against 37 CDRs and 8 ADRs. Most repeat the task, the commit, the changelog or the check result.
**Decision.** Write a CIR only when the work departed from its task or a decision in a way that matters, taught something surprising or ruled out an approach, accepted a risk or an important unverified result, or was a migration, release or incident. Otherwise the task's Final Summary holds it in two or three lines: what shipped, the merge commit, how it was checked, what was not verified. Decisions still get a CDR or ADR.
**Consequences.** Less to read and write, and a CIR signals that something is worth reading. A reader of a plain task looks at its Final Summary. Existing CIRs stay. Alternative not taken: keep one per task.
**Links.** RV-365
**Acceptance.** Accepted by the human 2026-12-23 (interactive decision).
