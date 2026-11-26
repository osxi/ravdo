---
id: doc-cir-114
title: 'CIR-0114: Rails preset'
type: other
created_date: '2026-11-25'
---

# CIR-0114: Rails preset

Status: done 2026-11-25 · Tasks: RV-18 · Decisions: CDR-0007 (setup default pattern), CDR-0008 (proposed) · Commits: b1c793e

**Scope / outcome.** A detected Rails app now installs with the `rails` preset: rspec or minitest, rubocop, `bundle install` setup, `bin/dev` run, database rules, a Playwright screenshot hint and Rails board categories.

**Changes** (significant only). `rails.toml`, `rails-tool` helper, privacy skip for the stock Kamal sample, fixture and tests, presets.md, README, CHANGELOG.

**Verification** RED then GREEN; related suites full (16 modules OK); fast check passed (191s). Real run on Ruby 4.0.10 and Rails 8.1.4.1: minitest and rspec scratch apps passed `check`; `run` served a page. Not verified: screenshot capture (no browser system libraries), PostgreSQL/MySQL, Procfile.dev apps.

**Deviations.** Screenshot is a hint only; no `test_full`; `run` is literally `bin/dev`.

**Discoveries and limits.** A new Rails 8.1 app failed the privacy scan on `.kamal/hooks/pre-deploy.sample`. Every detected stack now has a preset. Existing projects keep their settings.

**Follow-ups** (task ids). RV-182, RV-183, RV-184.

## Implementation notes (worker)

## Integration notes (coordinator)

## Implementation notes (worker)

## Integration notes (coordinator)
