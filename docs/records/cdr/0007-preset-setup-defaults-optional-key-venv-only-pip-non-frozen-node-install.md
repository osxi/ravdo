---
id: decision-cdr-7
title: 'CDR-0007: Preset setup defaults: optional key, venv-only pip, non-frozen node install'
date: '2026-11-25'
status: accepted
---

# CDR-0007: Preset setup defaults: optional key, venv-only pip, non-frozen node install

Status: accepted

**Context.** RV-120 gave the python, node, rust and go presets a default `[commands].setup`. The worker made three choices the human should judge.
**Decision.** (1) A preset may set `commands.setup` through `presets.OPTIONAL_KEYS`; `setup` stays out of `config.DEFAULTS` (no config-shape change, no migration). (2) Python setup runs `uv sync` when uv.lock and uv are present, otherwise `pip --require-virtualenv install -r requirements-dev.txt`, so it never installs into a system or conda interpreter. (3) Node setup runs a plain `<manager> install`, not a frozen install.
**Consequences.** (1) A second optional-key allowlist sits beside doctor's; RV-133 folds both into DEFAULTS with a release. (2) Conda and version-manager Pythons without a venv must edit the command. (3) Setup may rewrite the lockfile and dirty a worker worktree; the alternative is `npm ci` / `--frozen-lockfile`, which fails without a lockfile.
**Links.** RV-120, RV-119 (CIR-0041), RV-133, framework/presets/python/python-tool, framework/presets/node/node-tool, framework/lib/ravdo/presets.py.
**Acceptance.** Proposed by the coordinator 2026-11-25 at the RV-120 integration. Accepted by the human 2026-11-26 (coordinator prompt) with one amendment: (1) and (2) stand; (3) is replaced: node setup runs the manager's frozen install when a lockfile exists and the plain install otherwise, so setup never rewrites a committed lockfile. The same rule applies to the Rails preset's bundle install (CDR-0008). Implemented by RV-185; until it lands the plain install remains.
