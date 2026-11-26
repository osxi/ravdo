---
id: decision-cdr-6
title: 'CDR-0006: Telemetry accepted stays a bool; first pass is accepted with zero corrections'
date: '2026-11-25'
status: accepted
---

# CDR-0006: Telemetry accepted stays a bool; first pass is accepted with zero corrections

Status: accepted

**Context.** On 2026-11-12 the human deferred to the coordinator's recommendation that `accepted` take `first_pass`, `after_rework` or `rejected` and that `telemetry outcome` change to match integration.md, "implemented inside RV-82". RV-82 kept `accepted` a bool: `harvest.SIGNALS`, the store doc, `suggest` (first pass = accepted and corrections 0) and harvest's auto-written `accepted = True` all use it, so the doc and the command disagreed (RV-144).
**Decision.** `accepted` stays true or false. First-pass acceptance is `accepted` true with `corrections` 0; rework is carried by `corrections`. integration.md follows the command (RV-144, merged). This reverses the 2026-11-12 note.
**Consequences.** No migration and no information lost, since corrections already distinguishes first pass from rework. Alternative: the enum, which changes SIGNALS, the parser, harvest, suggest, the store and their tests, and migrates stored values; if chosen, supersede this CDR and file it as its own slice.
**Links.** RV-144, RV-82, framework/lib/ravdo/telemetry/harvest.py, framework/docs/process/integration.md, framework/docs/process/telemetry-store.md.
**Acceptance.** Proposed by the coordinator 2026-11-25 at the RV-144 integration. Accepted by the human 2026-11-25 (coordinator prompt): keep the bool; the enum is not pursued. Follow-ups: none.
