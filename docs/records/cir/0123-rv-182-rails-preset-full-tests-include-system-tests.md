---
id: doc-cir-123
title: 'CIR-0123: RV-182: Rails preset full tests include system tests'
type: other
created_date: '2026-11-26'
---

# CIR-0123: RV-182: Rails preset full tests include system tests

Worker: claude sonnet medium (provider, model, effort).

Title: RV-182: Rails preset full tests include system tests

Status: done 2026-11-26 · Tasks: RV-182 · Decisions: CDR-0008 · Commits: 535d702

**Scope / outcome.** In a minitest Rails project `test --full` and `check --full` run
`rails test:all`, system tests included; `test` and the fast check leave them out. Supersedes
CIR-0114's "no `test_full`".

**Changes.** `rails-tool test-full`, `rails.toml` `test_full`, tests, presets doc, CHANGELOG.

**Verification.** RED 8 failures; 5 related modules full OK; fast check `All checks passed.
(151s)`; real Rails 8.1.4.1 app on Ruby 4.0.10 with a `rack_test` system test: only the full runs
executed it. Not verified: real browser, real rspec app, upgrade, macOS, `check --full`.

**Deviations.** rspec runs the same in both; paths do not narrow the full run.

**Discoveries and limits.** A new Rails 8.1 app has no system test files until one is generated.

**Follow-ups.** PRE-023, PRE-024 (to be filed by the coordinator).

## Implementation notes (worker)

## Integration notes (coordinator)
