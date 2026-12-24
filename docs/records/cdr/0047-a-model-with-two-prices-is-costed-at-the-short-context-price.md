---
id: decision-cdr-47
title: 'CDR-0047: A model with two prices is costed at the short-context price'
date: '2026-12-23'
status: accepted
---

# CDR-0047: A model with two prices is costed at the short-context price

Status: accepted

**Context.** OpenAI's price page now lists a short-context and a long-context price in each cell. Telemetry stores the tokens of an attempt as totals, without the size of each request.
**Decision.** `telemetry prices` stores the short-context price, and costs use it.
**Alternatives.** The long price, which overstates most work; both prices, which needs request sizes that the store does not have.
**Consequences.** The cost of an attempt with very large requests can be an underestimate; `telemetry-store.md` says so.
**Evidence.** `test_telemetry_prices.py`; the coordinator read both live pages with the new parser on 2026-12-23.
**Links.** RV-383
**Acceptance.** Accepted by the human 2026-12-23 (interactive decision, before the launch).
