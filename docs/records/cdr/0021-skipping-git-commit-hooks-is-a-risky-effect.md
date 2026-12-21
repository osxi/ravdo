---
id: decision-cdr-21
title: 'CDR-0021: Skipping git commit hooks is a risky effect'
date: '2026-12-16'
status: accepted
---

# CDR-0021: Skipping git commit hooks is a risky effect

Status: accepted

**Context.** RV-284: `git commit -n` and `--no-verify` skip the `pre-commit` and `commit-msg` hooks, where a project puts its commit gates. CDR-0015 escalates git options that write, rewrite history or run a program; hook skipping was allowed.
**Decision.** Skipping a check (hooks) is a risky effect beside CDR-0015's three. `worker approve` escalates `git commit` with `-n`, `--no-verify` or any prefix git accepts for it (`--no-verif`, `--no-veri`), and is looser than git for the ambiguous ones. The shipped Claude settings ask before the long `--no-verify` spellings, as RV-283 did for other long options.
**Consequences.** A worker that skips a hook needs `--once`. Short `-n` still matches the Claude allow rules and does not prompt (RV-288), and the Codex rules are unchanged (RV-303). Alternatives not taken: leave it allowed and document it; hard-deny.
**Links.** RV-284, CIR-0206, CDR-0015, RV-283, RV-288, RV-303. Evidence: git 2.47.3 probe; a sweep of 1150 `git commit` lines (no allowed commit skipped `pre-commit`); a seeded 4000-line differential (432 changes, all allow to escalate).
**Update 2026-12-21.** RV-335: superseded by ADR-0008 once the human accepts it; until then this decision stands.
**Acceptance.** Accepted as built by the human 2026-12-16 (interactive decision during batch 10).
