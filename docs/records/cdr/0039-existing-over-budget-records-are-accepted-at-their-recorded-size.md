---
id: decision-cdr-39
title: 'CDR-0039: Existing over-budget records are accepted at their recorded size'
date: '2026-12-23'
status: accepted
---

# CDR-0039: Existing over-budget records are accepted at their recorded size

Status: accepted

**Context.** A project that adopts ravdo can already have CIRs and task descriptions over the word budgets. Raising the limits would loosen them for new documents too.
**Decision.** `docs-budget --baseline` writes the word counts of those documents, by id, to a committed `.ravdo-docs-budget.json`. A listed document passes until it grows; new ones must fit. Entry docs and handoffs are never listed. Running the command again accepts whatever is over budget then.
**Consequences.** Old records stop failing without a looser limit. A rerun can accept new overruns; the guard is that it prints each one and the file's diff is reviewed. Alternatives not taken: a second flag for new entries, exemption by id or date, a hand-kept list in `ravdo.toml`.
**Links.** RV-362
**Acceptance.** Accepted by the human 2026-12-23 (interactive decision).
