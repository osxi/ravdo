---
id: decision-cdr-12
title: 'CDR-0012: Worker approve trusts an option-capable glob only for named commands'
date: '2026-11-28'
status: accepted
---

# CDR-0012: Worker approve trusts an option-capable glob only for named commands

Status: accepted

**Context.** RV-245: a file or folder name can turn an unquoted glob into an option. In scratch probes `sed -n p *` ran `echo`, `grep x */x` read `../x`, `git diff --output=*/x` overwrote `../x` and `git commit -m second *` amended. The policy cannot read what the expanded words will be.
**Decision.** `glob_risk()` escalates (exit 3), under any allow rule, a glob first in a word or after a leading `-`, except for `cat`, `head`, `ls`, `pwd`, `tail` and `grep`; a glob in the first path component before a `/` escalates for `grep` too. No line becomes newly denied.
**Consequences.** `git add *`, `wc -l *`, `git diff */x`, `grep -r TODO */` and configured rules such as `python3 scripts/*` need `--once`; no opt-out. `./*` or `src/*` avoids it. `--` is not modeled. Exempt commands can still be steered (a file named `-f` may make `tail -n 5 *` follow; not run). Only GNU tools on Linux were probed. Alternatives not taken: only `sed` and `/` forms; a list of dangerous commands; honor `--`; hard-deny. Independent of CDR-0011's outcome.
**Links.** RV-245, CIR-0166, CDR-0011, RV-258, RV-259, RV-260. Evidence: seeded differential (60,000 lines old against new: 9,684 allow to escalate, no other change).
**Update 2026-12-21.** RV-335: superseded by ADR-0008 once the human accepts it; until then this decision stands.
**Acceptance.** Accepted as is by the human 2026-11-28 (interactive decision during batch 7); clears RV-245's review-debt. Follow-ups: RV-258, RV-259, RV-260.
