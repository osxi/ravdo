---
id: doc-cir-117
title: 'CIR-0117: RV-174: shell expansions escalate in worker approve'
type: other
created_date: '2026-11-26'
---

# CIR-0117: RV-174: shell expansions escalate in worker approve

Status: done 2026-11-26 · Tasks: RV-174 · Decisions: None · Commits: 5ab90f7, 42d1e74

**Scope / outcome.** `worker approve` no longer allows a command whose shell expansion can hide a
path outside the worktree. Such a command escalates (exit 3); deny rules still deny.

**Changes** (significant only). approvals.py `expansion()` called from `classify()`;
worker-approvals.md; CHANGELOG; three policy tests.

**Verification** Fast check passed; full tests of the approvals and worker suites passed; a
throwaway fuzz of 40,000 lines against bash 5.2 found no unflagged expansion within its alphabet.
Not verified: a live prompt, shells other than bash 5.2. Worker: claude sonnet medium.

**Deviations.** A literal leading `~/` stays deny. Any live `$` escalates. The loose brace match
escalates some git reflog ranges.

**Discoveries and limits.** The tokenizer drops quotes, so the check reads the raw line. A Python
`\s` class is wider than bash's word breaks and let a brace list through until the second commit.
Inside double quotes the tokenizer keeps a backslash before `$` (harmless). Globs that can match
`..` in sh or in bash with `globskipdots` off are still allowed.

**Follow-ups** (task ids). Glob follow-up, id assigned when filed.

## Implementation notes (worker)

## Integration notes (coordinator)
