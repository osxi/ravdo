---
id: doc-cir-239
title: 'CIR-0239: RV-335: review edge cases become Known limitations lines, and the OS sandbox is the worker boundary'
type: other
created_date: '2026-12-22'
---

# CIR-0239: RV-335: review edge cases become Known limitations lines, and the OS sandbox is the worker boundary

**Scope.** RV-335: stop review edge cases from becoming tasks.

**Changes.** The managed block, worker contract, integration playbook, handoff template and this
repo's Definition of Done say an edge case is a `## Known limitations` line in the owning doc, and
a task only for real user impact or the security boundary. `followups` refuses a bullet without
`why: user` or `why: security`. ADR-0008 records the OS sandbox as the worker boundary and
supersedes eleven CDRs about `worker approve` and the shipped rules. No rule or approval behavior
changed.

**Verification.** RED then GREEN for `followups`. Full suite: one docs test failed, fixed and
rerun alone in full mode. Fast check: `All checks passed.`

**Not verified.** No consumer upgrade; no sandbox probe (RV-343).

**Deviations.** `why` is checked but not stored on the filed task. Seeded board config unchanged.

**Follow-ups.** None.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish`: `check --full` `All checks passed. (468s)`, pushed. Worker claude sonnet
high, first pass. The human accepted ADR-0008 as written on 2026-12-22, after being told the three
points in its Acceptance section; the coordinator then marked the eleven CDRs superseded on the branch
before the merge. `SECURITY.md` (RV-340) now links the ADR.

No approve or ask-rule task was filed while this landed: RV-348 to RV-350 cover the Codex done signal,
a live Codex sandbox run and fast-suite speed. The CDR candidates section is None. Not verified: an
upgrade in a consuming project; the sandbox itself (RV-343).
