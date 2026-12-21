---
id: decision-cdr-11
title: 'CDR-0011: Worker approve trusts sed only through an option and script allowlist'
date: '2026-11-28'
status: accepted
---

# CDR-0011: Worker approve trusts sed only through an option and script allowlist

Status: accepted

**Context.** RV-244: GNU sed runs a command (`e`), reads (`r`) or writes (`w`) a file from its script, so `sed -n '1e git push' notes.txt` was allowed under the `sed -n` rule and skipped the deny rules. Finding those commands means parsing sed's regexes, delimiters, flags and option order; a parser mistake allows a command.
**Decision.** `judge()` checks every `sed` line after the deny rules and before the allow rules: options must be on a short allowlist and the script must be `;`-separated `p P l = d n N q Q`, each after at most two addresses and an optional `!`. Anything else escalates (exit 3); no line becomes newly denied.
**Consequences.** Harmless `s///p`, `{...}`, `y`, `a/i/c`, labels and custom delimiters need `--once` until RV-254; `-i`, `-f` and options after the script escalate. The check applies under any allow rule, so a project's broader `sed` allow is narrowed with no opt-out; `gsed` is not covered. Only GNU sed 4.9 was tested. Alternatives not taken: search for `e`/`r`/`w` (parser risk); check only under the `sed -n` rule; hard-deny.
**Links.** RV-244, CIR-0164, RV-245, RV-254, RV-255. Evidence: seeded differential against `sed --sandbox` (42,999 scripts, no untrusted command accepted).
**Update 2026-12-21.** RV-335: superseded by ADR-0008 once the human accepts it; until then this decision stands.
**Acceptance.** Accepted as is by the human 2026-11-28 (interactive decision during batch 7); clears RV-244's review-debt. Follow-ups: RV-254, RV-255.
