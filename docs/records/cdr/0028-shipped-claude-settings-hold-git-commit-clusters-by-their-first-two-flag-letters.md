---
id: decision-cdr-28
title: 'CDR-0028: Shipped Claude settings hold git commit clusters by their first two flag letters'
date: '2026-12-21'
status: accepted
---

# CDR-0028: Shipped Claude settings hold git commit clusters by their first two flag letters

Status: accepted

**Context.** RV-313: `git status -v` and short git clusters with two or more flag letters before a risky one (`git commit -aie`) ran unprompted under the shipped Claude worker settings. Claude Code's `*` crosses spaces, so a rule cannot say "this letter anywhere in one word"; `-a*e*` would hold ordinary messages.
**Decision.** `commit`: any word that starts with two flag letters (of `q s a i o z`) prompts, so longer clusters do too. `add` and `status`: exact clusters, with the risky letter after up to two leading flag letters. `git status --verb*` and `-v` prompt. 299 `ask` rules in `claude-settings.json`; a test built from `approvals.GIT_SHORT` fails when a new letter lacks its rules.
**Consequences.** Harmless `git commit -qam x`, `-asm x`, `-sam x` now prompt (`-am x`, `-sm x`, `-qm x` do not). `add` and `status` keep a three-letter gap (RV-328). The new later-word forms can hold on later text when Claude Code matches a line whole, as CDR-0027 accepts. Alternatives not taken: exact three-letter commit clusters (about 500 rules, misses longer ones); prefixes for `add` and `status` (would hold `git add -nv x`, `git status -sb`); a hook (not tried).
**Links.** RV-313, CIR-0229, CDR-0015, CDR-0027, RV-328. Evidence: live headless probes (Claude Code 2.1.353, haiku) in `default` and `auto` with a control run on the old settings.
**Update 2026-12-21.** RV-335: superseded by ADR-0008 once the human accepts it; until then this decision stands.
**Acceptance.** Accepted as built by the human 2026-12-21 (interactive decision during batch 12, before merge). RV-313 merged with check --full and CI green (CIR-0229).
