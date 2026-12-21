---
id: decision-cdr-24
title: 'CDR-0024: A git commit that can open the editor escalates'
date: '2026-12-20'
status: accepted
---

# CDR-0024: A git commit that can open the editor escalates

Status: accepted

**Context.** RV-285: a `git commit` with no message source opens the configured editor, a program that a headless worker can hang in. `--edit` already escalated as "run the editor" (CDR-0015); a bare commit was allowed.
**Decision.** `worker approve` judges the absence of a message source: a `git commit` without `-m`, `-F`, `-C`, `--no-edit`, a dry-run form or help escalates, as does one where a `--no-` word can cancel a source. The policy is stricter than git: long names count only when written in full, and nothing after `--` or inside another option's value counts. The reason is applied last, so no other verdict changes. The shipped Claude settings and Codex rules are unchanged, because their rules cannot express "no `-m`" (RV-306).
**Consequences.** A bare commit needs `--once`, or the worker adds `-m` or `--no-edit`, also to conclude a merge. Some harmless spellings escalate (133 in the sweep, such as `--mes=x`). A future git `--no-` form that cancels a source is allowed until it is listed. Alternatives not taken: document it as allowed; hard-deny; `ask` rules only.
**Links.** RV-285, CIR-0212, CDR-0015, CDR-0021, RV-306. Evidence: stub-editor sweeps on git 2.47.3 (1530 argument lists; every `git commit` option before and after each no-editor form, 2236 lines, of which 1677 were allowed and 0 started the editor); a seeded 4000-line differential (1014 changes, all allow to escalate).
**Update 2026-12-21.** RV-306 (CIR-0220) added exact ask rules for `git commit`, `git commit -a` and `git commit --all` to the shipped Claude settings; the Codex rules are still unchanged. The decision itself is unchanged.
**Update 2026-12-21.** RV-335: superseded by ADR-0008 once the human accepts it; until then this decision stands.
**Acceptance.** Accepted as built by the human 2026-12-20 (interactive decision during batch 10).
