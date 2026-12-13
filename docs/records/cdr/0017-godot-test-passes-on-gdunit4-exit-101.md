---
id: decision-cdr-17
title: 'CDR-0017: Godot test passes on GdUnit4 exit 101'
date: '2026-12-13'
status: accepted
---

# CDR-0017: Godot test passes on GdUnit4 exit 101

Status: accepted

**Context.** RV-126 ran the Godot preset on Godot 4.7.2 and GdUnit4 6.2.3. GdUnit4 exits 101 when every test passed but it saw warnings such as orphan nodes, which scene code triggers easily; it exits 100 first when anything fails. The wrapper treated 101 as a failure, so warnings failed `check`.
**Decision.** `godot-tool test` maps GdUnit4 exit 101 to success and prints a note on stderr. Every other nonzero code still fails.
**Consequences.** An orphan-node leak no longer fails the gate. `check` shows passing jobs as one line, so the note is visible only in `reports/check/`. Alternatives not taken: keep failing on 101; an opt-in strict setting.
**Links.** RV-126, CIR-0201. Evidence: real run with an orphan node and no failures, exit 101; orphan plus failure, exit 100.
**Acceptance.** Accepted as built by the human 2026-12-13 (interactive decision during batch 10).
