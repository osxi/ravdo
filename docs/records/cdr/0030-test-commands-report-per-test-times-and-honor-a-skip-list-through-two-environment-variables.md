---
id: decision-cdr-30
title: 'CDR-0030: Test commands report per-test times and honor a skip list through two environment variables'
date: '2026-12-22'
status: accepted
---

# CDR-0030: Test commands report per-test times and honor a skip list through two environment variables

Status: accepted

**Context.** RV-81: a project can cap each fast test with `[check.time_budget]`, off by default. ravdo runs a whole test command and does not see single tests.
**Decision.** The project's test command does its part. It appends one `{"test": id, "secs": number or null}` line per discovered test to the file named by `RAVDO_TEST_TIMES`, and does not run the ids listed in the file named by `RAVDO_SKIP_TESTS`. `check` sets both on the `test` job and judges the times.
**Consequences.** The two names and the line format become a public interface: changing them later breaks projects that use budgets. No preset supports it yet, so setting the key without such a command fails the check (RV-351). Projects that leave the key unset see no change. Alternatives not taken: parse each runner's output (specific to each stack), or read JUnit XML (not every runner writes it, and it carries no skip list).
**Links.** RV-81, CIR-0245, RV-351
**Acceptance.** Accepted as built by the human 2026-12-22 (interactive decision after merge); the feature ships off by default. RV-81 merged with check --full and CI green (CIR-0245). Follow-up: RV-351.
