---
id: decision-cdr-50
title: 'CDR-0050: Failed full checks are counted beside accepted'
date: '2026-12-24'
status: accepted
---

# CDR-0050: Failed full checks are counted beside accepted

Status: accepted

**Context.** The approval table's evidence could not show a bad result. `accepted` is true for every slice that landed, and the store keeps only the latest `check_full`, so a pass replaced the failure before it. Since CDR-0049 only a commit that passed can land.
**Decision.** `accepted` keeps its meaning: the slice was merged. Failed full checks are stored as their own count, `check_failures`, and `telemetry suggest` shows them beside the final result.
**Alternatives.** Give `accepted` a false or graded value: rejected in CDR-0006. Keep only the latest `check_full`: a pass overwrites it. Read old lines of the store: other store adapters need not keep them.
**Consequences.** No migration. A slice from before the count shows as not recorded, not as clean. The count does not rank a row; the human reads it.
**Evidence.** `test_telemetry_outcomes.py`, `test_telemetry_suggest.py`, `test_worker_land.py`.
**Links.** RV-385, CDR-0006, CDR-0049
**Acceptance.** Accepted by the human 2026-12-23 (interactive decision, before the launch).
