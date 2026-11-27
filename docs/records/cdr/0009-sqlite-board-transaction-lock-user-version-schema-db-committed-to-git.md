---
id: decision-cdr-9
title: 'CDR-0009: SQLite board: transaction lock, user_version schema, DB committed to git'
date: '2026-11-26'
status: accepted
---

# CDR-0009: SQLite board: transaction lock, user_version schema, DB committed to git

Status: accepted

**Context.** RV-47 adds a bundled stdlib sqlite board backend. The worker chose how it locks, versions its schema and stores the database.
**Decision.** `create` runs inside one `BEGIN IMMEDIATE` transaction, with a UNIQUE roadmap column and a 30 s busy timeout, instead of the SDK's `.board.lock` directory. The schema version is `PRAGMA user_version`, and an ordered migration list runs on open; a newer version is refused. The database is `board/board.sqlite3`, committed to git. `export <dir>` and `import <dir>` round-trip the board through flat files.
**Consequences.** Parallel worktrees cannot merge a binary `board.sqlite3`, so the sqlite board fits one checkout or a shared path better than Herdr worker waves; flat-files export is the reviewable form. Alternatives not taken: the SDK lock directory around a deferred transaction, a version table (the guide recommends one for Postgres), and a gitignored DB.
**Links.** RV-47, CIR-0116, ADR-0006, RV-151
**Acceptance.** Accepted as is by the human 2026-11-26 (coordinator prompt after the fourth 12-slice batch); clears RV-47's review-debt. Follow-ups: none.
