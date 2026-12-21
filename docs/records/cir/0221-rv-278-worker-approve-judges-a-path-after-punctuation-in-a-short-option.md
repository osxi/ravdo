---
id: doc-cir-221
title: 'CIR-0221: RV-278: worker approve judges a path after punctuation in a short option'
type: other
created_date: '2026-12-20'
---

# CIR-0221: RV-278: worker approve judges a path after punctuation in a short option

Worker: claude sonnet high.

Status: done 2026-12-20 · Tasks: RV-278 · Decisions: CDR-0010, CDR-0012, CDR-0022 · Commits: 2ae32da

**Scope / outcome.** `worker approve` escalates `-Wl,/etc/x` and `-Wl,-L../x` under any allow rule;
before, they were allowed.

**Changes** (significant only). `approvals.py`: `SEPARATOR`, `NESTED_CLUSTER`, `attached_risk()`.
Tests, `worker-approvals.md`, CHANGELOG.

**Verification** RED: 14 failures, then 5 for nested options. Related suites green under
`test --full`; worker `check --jobs 4`: `All checks passed. (734s)`. Seeded 4000-line differential:
426 changes allow to escalate, none newly allowed or softened. Not verified: zsh, macOS, a live
prompt.

**Deviations.** `.`, `/` and `~` do not start a value; escalation only.

**Discoveries and limits.** Some harmless words now escalate (`git diff -B50%/70%`). Long options
and words with no dash are not judged this way.

**Follow-ups** (task ids). Long options and words with no dash (PRC-143).

## Implementation notes (worker)

## Integration notes (coordinator)
