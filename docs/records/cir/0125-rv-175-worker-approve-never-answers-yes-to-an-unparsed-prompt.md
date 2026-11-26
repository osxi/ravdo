---
id: doc-cir-125
title: 'CIR-0125: RV-175: worker approve never answers yes to an unparsed prompt'
type: other
created_date: '2026-11-26'
---

# CIR-0125: RV-175: worker approve never answers yes to an unparsed prompt

Status: done 2026-11-26 · Tasks: RV-175 · Decisions: None · Commits: 44298c8

**Scope / outcome.** `worker approve` no longer answers yes to a prompt with no parsed command:
`--once` and `--always` exit 1 with nothing sent; `--deny` still works.

**Changes** (significant only). approvals.py `decide()` and the ESCALATE flag hint;
worker-approvals.md; delegation.md; CHANGELOG; one test.

**Verification** RED (`--once` answered, exit 0) then GREEN; ten related modules passed with
`--full`; fast check `All checks passed. (124s)`. Not verified: a live prompt. Worker: claude
sonnet medium.

**Deviations.** `--always` is refused too.

**Discoveries and limits.** The refusal depends on the parser leaving the command empty; the
RV-176 stale Codex line can still supply a wrong one.

**Follow-ups** (task ids). PRC-071 and PRC-072, ids assigned when filed.

## Implementation notes (worker)

## Integration notes (coordinator)
