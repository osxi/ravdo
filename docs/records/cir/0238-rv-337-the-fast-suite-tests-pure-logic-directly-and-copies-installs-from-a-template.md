---
id: doc-cir-238
title: 'CIR-0238: RV-337: the fast suite tests pure logic directly and copies installs from a template'
type: other
created_date: '2026-12-22'
---

# CIR-0238: RV-337: the fast suite tests pure logic directly and copies installs from a template

**Summary.** The fast suite spent 40% of its module time in two modules that built a full
`ravdo init` per test and ran the job under test in subprocesses. Pure logic is now tested
directly, installs are copied from a template built once, and heavy e2e tests are full-only.

**Module time, fast suite, before and after** (back to back, one machine, 4 jobs):

| Module | Before | After |
| --- | --- | --- |
| test_upgrade | 116.4s | 28.8s |
| test_changelog_check | 82.4s | 11.0s |
| test_install | 82.9s | 58.9s |
| whole suite (module time) | 827s | 642s |
| whole suite (wall) | 264s | 165s |

The task's earlier measurement was 1,166s module time (test_upgrade 243s, test_changelog_check
224s); absolute numbers move with load from other worktrees, so compare the pairs above.

**What changed.** Changelog guard: parser and heading rules tested on text; job and `accept`
in process with faked tags; `tagged()` tested on a real repo; installed-project tests copy a
template and run the changelog steps in process; two e2e tests stay. Upgrade: sources and
installed projects built once per module and copied; heavy e2e marked slow. Install: signal and
two failure tests marked slow.

**Coverage.** Every old test remains by name; all slow tests pass under `test --full`.

**Risks.** The fast check no longer runs signal, encoding, link and price upgrade paths; only
`check --full` does. Fake tags could drift from real git; `TaggedFileTest` pins the real behavior.

**Open.** Under-60s wall needs the follow-up on the other heavy modules.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (1062be4): `check --full` `All checks passed. (213s)`, pushed, hosted CI
passed. Worker claude sonnet high, first pass. The machine was rebooted between the handoff and the
merge; the branch was committed and clean.

The coordinator read the whole diff. No test name was removed; nine were added. Tests that fake release
tags rest on `TaggedFileTest`, which runs `tagged()` against a real repository.

Criterion #3 is met in part and left unchecked: some install and upgrade end-to-end tests still run in
the fast suite, by the worker's choice of one or two per behavior. RV-350 (EN-013) carries the rest and the
60s target in the title, which was not reached (165s wall on a loaded machine). EN-014 was not filed:
RV-81 already covers a per-test budget. No CDR candidates. Not verified: macOS.
