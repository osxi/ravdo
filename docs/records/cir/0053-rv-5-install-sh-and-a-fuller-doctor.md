---
id: doc-cir-53
title: 'CIR-0053: RV-5 install.sh and a fuller doctor'
type: other
created_date: '2026-11-08'
---

# CIR-0053: RV-5 install.sh and a fuller doctor

Status: done 2026-11-08 · Tasks: RV-5 · Decisions: none (CDR candidate filed as RV-130) · Commits: merge of feat/rv-5-install-doctor (board conflict resolved by hand)

**Scope / outcome.** `install.sh` at the repo root finds Python 3.11+ and git, lists every problem at once and writes nothing, and otherwise runs `framework/ravdo init`. `doctor` now also reports managed files that differ from the lock (modified, added, removed), unknown ravdo.toml keys with a "did you mean" hint, optional tools (herdr, claude, codex, pinned Backlog.md) as info, a newer release tag (info, never fails) and a failing capabilities call from an external board backend. Plugins, overrides and the board backend line already existed (AC4).

**Changes** (significant only). install.sh; framework/lib/ravdo/doctor_checks.py (new); doctor.py (one `integrity_report` call); tests/test_doctor_checks.py (25), tests/test_install_script.py (11); README install section; adapters.md and plugins.md.

**Verification** RED on both new test modules, then GREEN; worker fast check green; scratch install via install.sh gives `doctor: clean`, and appending to `.ravdo/VERSION` gives `managed file modified`, exit 1. check --full green (47s) after merge; doctor clean on this repo. Not verified: a real remote tag listing (file:// only), dash or non-macOS sh, a symlinked install.sh.

**Deviations.** Lock drift and unknown keys fail doctor; a missing lock is info. The capabilities call runs only for external backends, because existing tests forbid doctor calling in-process adapters. Backlog.md is reported as its pinned version, not run through npx (which would download it). Known optional keys missing from config.DEFAULTS sit in an allowlist in doctor_checks.py (RV-133).

**Discoveries and limits.** AC3 can't be reached from a fresh install: init records `source: local`, so the newer-release check prints "skipped" until `upgrade --from <url>`. Recording the origin URL touches ADR-0002's path-free lock and needs a human decision (RV-130). Offline, the remote listing can wait up to 10s.

**Follow-ups** (task ids). RV-130 (decide on recording the release source), RV-131 (doctor --offline, check.extra tools), RV-132 (install.sh via symlink, dash), RV-133 (move the allowlist into defaults with a release).

## Implementation notes (worker)

Worker: claude sonnet high; accepted first pass.
