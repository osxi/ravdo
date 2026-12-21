---
id: decision-cdr-15
title: 'CDR-0015: Worker approve judges git by a list of risky typed options'
date: '2026-11-29'
status: accepted
---

# CDR-0015: Worker approve judges git by a list of risky typed options

Status: accepted

**Context.** RV-260: typed options let allowed git commands write a file (`git diff --output=x`), rewrite history (`git commit --amend`) or run a program, and git takes abbreviations and clusters. CDR-0011 trusts `sed` through an allowlist, but `git diff` and `git log` have many harmless options.
**Decision.** `git_risk()` escalates (exit 3), under any allow rule, the listed risky options of `git add`, `commit`, `status`, `diff`, `log` and `show`. Any start of a long name counts, and an unknown short letter of `add`, `commit` or `status` escalates. `-v` of `status` and `commit`, which can run a configured textconv program, escalates; `log -p`, `-S` and `-G`, which can too, stay allowed, as plain `git diff` already runs it. No line becomes newly denied.
**Consequences.** A risky long option that a future git adds is allowed until it is listed. Some harmless lines escalate (`git status -sv`, `git commit -m --amend`), with no opt-out. Configuration, attributes and hooks are not judged. The rule sees only lines that prompt, and the shipped Claude settings allow these commands (RV-283). Only git 2.47.3 on Linux was probed. Alternatives not taken: an option allowlist as in CDR-0011; only the criterion lines; escalate `log -p`, `-S` and `-G` too; hard-deny.
**Links.** RV-260, CIR-0185, CDR-0011, RV-276, RV-282, RV-283, RV-284, RV-285. Evidence: option sweep in scratch repositories; two seeded 4000-line differentials (only allow to escalate).
**Update 2026-12-21.** RV-335: superseded by ADR-0008 once the human accepts it; until then this decision stands.
**Acceptance.** Accepted as built by the human 2026-11-29 (interactive decision during batch 8).
