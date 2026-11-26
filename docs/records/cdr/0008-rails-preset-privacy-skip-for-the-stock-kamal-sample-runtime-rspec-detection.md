---
id: decision-cdr-8
title: 'CDR-0008: Rails preset: privacy skip for the stock Kamal sample, runtime rspec detection'
date: '2026-11-25'
status: accepted
---

# CDR-0008: Rails preset: privacy skip for the stock Kamal sample, runtime rspec detection

Status: accepted

**Context.** RV-18 added a Rails preset and ran it on real Rails 8.1 apps. Two choices go beyond the task text.
**Decision.** (1) The preset adds `[privacy] skip_prefixes` for `.kamal/hooks/pre-deploy.sample`, which `rails new` writes with a GitHub SSH remote (user git, read as an email), so a fresh app passes `check`. (2) rails-tool picks rspec at run time when `.rspec`, `spec/rails_helper.rb` or `rspec-rails` in Gemfile.lock is present, even beside `test/`.
**Consequences.** (1) That path is never scanned, even if edited; alternatives were an `allow_emails` entry for the git user at github.com (allowed everywhere) or teaching the scanner SSH remotes. (2) A half-migrated app runs only rspec and must edit `[commands] test`. Setup is a plain `bundle install` under CDR-0007 (coordinator's launch note, not a human choice).
**Links.** RV-18, CDR-0007, framework/presets/rails.toml, framework/presets/rails/rails-tool, tests/test_rails_preset.py.
**Acceptance.** Proposed by the coordinator 2026-11-25 at the RV-18 integration. Accepted by the human 2026-11-26 (coordinator prompt): (2) runtime rspec detection stands. (1) stands only until the privacy scan treats `git@host:path` as a git remote for every project (RV-186), after which the preset drops its skip. Setup follows CDR-0007's amended rule: `bundle install` frozen when Gemfile.lock exists (RV-185). 2026-11-26: (1) ended by RV-186 (CIR-0122); the Rails preset has no privacy skip. RV-185 landed (CIR-0119).
