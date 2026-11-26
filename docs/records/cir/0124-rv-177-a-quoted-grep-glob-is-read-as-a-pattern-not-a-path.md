---
id: doc-cir-124
title: 'CIR-0124: RV-177: a quoted grep glob is read as a pattern, not a path'
type: other
created_date: '2026-11-26'
---

# CIR-0124: RV-177: a quoted grep glob is read as a pattern, not a path

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-26 · Tasks: RV-177 · Decisions: None · Commits: 5da7b70, e5bf063

**Scope / outcome.** `worker approve` no longer denies a `grep` pattern for a quoted or escaped
glob character on a line it reads as bash does. Unquoted ones are still checked as paths.

**Changes** (significant only). approvals.py `Word`, `scan()`, `live_globs()`, `split()`, `judge()`;
tests; worker-approvals.md; CHANGELOG.

**Verification** RED then GREEN; full approvals and worker suites passed; fast check
`All checks passed. (233s)`. A 300,000-line differential against the base found no unexplained
deny-to-allow change. Not verified: a live prompt, other shells, a populated directory.

**Deviations.** All four glob characters are covered. Quoting is not trusted after a command prefix
or beside expansions, carriage returns, quoted operators or most redirects.

**Discoveries and limits.** Review found the first version turned some denies into allows through
older parsing gaps. Those gaps still let `grep` read an outside file unasked.

**Follow-ups** (task ids). PRC-070 task, id assigned when filed.

## Implementation notes (worker)

## Integration notes (coordinator)
