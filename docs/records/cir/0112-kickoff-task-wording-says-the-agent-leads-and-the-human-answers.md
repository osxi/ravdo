---
id: doc-cir-112
title: 'CIR-0112: Kickoff task wording says the agent leads and the human answers'
type: other
created_date: '2026-11-25'
---

# CIR-0112: Kickoff task wording says the agent leads and the human answers

**Scope / outcome.** A fresh install's seeded kickoff task and the init `next:` line now say the agent leads the kickoff conversation and the human answers and accepts each record. kickoff.md states the same roles. RV-99.

**Changes** (significant only). `install.py` KICKOFF title and body, the init `next:` print, one paragraph in `kickoff.md`, and one new test in `tests/test_install.py`.

**Verification** RED captured on the new test (old seeded text). `test --full` on test_install, test_process_docs, test_readme: OK. Fast `check --jobs 4` on 4c50fc1: `All checks passed. (265s)`. An earlier fast run failed once in `test_task_fields` on `npx` and passed on rerun; not reproduced. Not verified: `check --full`, a human read of the first hour, a scratch install.

**Deviations.** Title and body reworded as well as the next line; see the handoff's Deviations section.

**Discoveries and limits.** The fast check's `test_task_fields` `npx` dependency can fail under parallel jobs; one failure observed, not reproduced.

**Follow-ups** None.

## Implementation notes (worker)
Test-first: the new test failed on the old wording, then the wording change made it pass. The first `format` run reformatted my two edited files only.

## Integration notes (coordinator)
Pending the coordinator's `check --full` before merge.

## Implementation notes (worker)

## Integration notes (coordinator)
