---
id: decision-cdr-10
title: 'CDR-0010: Worker approve escalates any possible named redirect'
date: '2026-11-28'
status: accepted
---

# CDR-0010: Worker approve escalates any possible named redirect

Status: accepted

**Context.** RV-230: bash takes an unquoted `{name}` or `{a[sub]}` touching `<` or `>` as a named redirect and removes it from the command's words, so `grep -e {v}>o -e /etc/passwd` reads `/etc/passwd`. The policy read `{v}` as a word and allowed the line.
**Decision.** `classify()` escalates (exit 3) a line it would otherwise allow when an unquoted `{...}` starts a word and touches `<` or `>`. The policy does not model which words bash removes, so no line becomes newly allowed or newly denied.
**Consequences.** Harmless uses such as `ls {v}>o` now need `--once`; the match is looser than bash (`{1}>o` escalates too). Deny rules still read `{v}` as a word, so `git {v}>o push` escalates rather than denies (RV-238). Alternative not taken: treat `{name}` as part of the redirect, like a descriptor number. Deny rules would then see through it, but the criterion line would deny, array forms would still need escalation, and a mistake in the name rules opens an allow. Evidence: a seeded bash 5.2 differential, 46,904 lines with 0 differences (125 with the check disabled).
**Links.** RV-230, CIR-0154, RV-232 (CIR-0161 rests on it), RV-238
**Update 2026-12-21.** RV-335: superseded by ADR-0008 once the human accepts it; until then this decision stands.
**Acceptance.** Accepted as is by the human 2026-11-28 (batch 7 approval); clears RV-230's review-debt. Follow-ups: RV-238, RV-249.
