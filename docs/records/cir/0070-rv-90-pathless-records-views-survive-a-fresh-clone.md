---
id: doc-cir-70
title: 'CIR-0070: RV-90 Pathless records views survive a fresh clone'
type: other
created_date: '2026-11-24'
---

# CIR-0070: RV-90 Pathless records views survive a fresh clone

Status: done 2026-11-24 · Tasks: RV-90 · Decisions: none · Commits: f9d8375

**Scope / outcome.** With a pathless records store, `records check` failed on a fresh clone because the disposable views under `reports/records/` are gitignored and do not exist yet. In check mode a missing view is no longer stale; a view that exists but differs still fails. `records sync` still writes the views.

**Changes** (significant only). framework/lib/ravdo/records_views.py, framework/docs/process/records.md, tests/test_records_store.py (new fresh-clone test).

**Verification** The new test failed first and then passed. Worker `check --jobs 4`: All checks passed. Coordinator `worker finish` `check --full`: All checks passed (349s). Not verified: a real `git clone` with a third-party pathless store; simulated by deleting `reports/`.

**Deviations.** Check does not render the views in memory; it stays read-only and cheap.

**Discoveries and limits.** On a fresh clone, the committed Decisions/Documents links point nowhere until `records sync` runs.

**Follow-ups** (task ids). None filed. The handoff's optional idea (init or doctor hints to run `records sync` after a clone) is left there.

## Implementation notes (worker)

Worker: claude sonnet effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Reachable: yes, `records check` (and `check`) on any fresh clone with a pathless store.
