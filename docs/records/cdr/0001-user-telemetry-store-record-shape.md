---
id: decision-cdr-1
title: 'CDR-0001: User telemetry store record shape'
date: '2026-11-08'
status: accepted
---

# CDR-0001: User telemetry store record shape

Status: accepted

**Context.** `ravdo telemetry share` (RV-14) copies each project's attempt, outcome and timing records into one per-user store. Record ids are only unique within a project (outcome ids such as `RV-1:accepted` repeat), and a record's `kind` field already means attempt, outcome or timing. RV-15 (`telemetry suggest --scope user`) and later readers will depend on this shape.

**Decision.** In the user store each record keeps its fields, gets the id `<project>:<original id>`, keeps the original as `source_id`, and gets a `tags` object `{project, kind, stack}` (project kind lives under `tags.kind`). Collections stay the bundled append-only JSONL files.

**Consequences.** Projects never overwrite each other and sharing stays idempotent. Readers filter by `tags`. Renaming a project creates new ids, so its records appear twice under both names. Changing the shape later needs a migration, though the store can also be rebuilt by deleting it and re-running share in each project. Alternatives considered: raw ids with top-level tags (collide); one file per project (harder to query across projects).

**Links.** RV-14, RV-15, CIR for RV-14, tests/test_telemetry_share.py `test_projects_with_the_same_record_id_stay_apart`.

**Acceptance.** Accepted by the human 2026-11-08 at RV-14 integration (coordinator prompt); unblocks RV-15.
