---
id: doc-cir-139
title: 'CIR-0139: RV-202: init takes the project''s changelog path'
type: other
created_date: '2026-11-27'
---

# CIR-0139: RV-202: init takes the project's changelog path

Worker: claude sonnet medium.

Status: done · Tasks: RV-202 · Decisions: none · Commits: 080e1e8, 4ea260d on feat/rv-202-init-changelog-path

**Scope / outcome.** `init --changelog PATH` writes `[project] changelog`; the install commit holds the union rule for that path. `""` writes no rule.

**Changes** (significant only). `install.py`, `init_questions.py`, `tomlwrite.py`; README, CHANGELOG, usage, tests.

**Verification.** RED then GREEN; 10 related modules `test --full` OK; `check --jobs 4`: All checks passed. (381s). Not verified: interactive TTY, non-Linux git.

**Deviations.** Flag without a question; key written whenever the flag is given; TOML writer fixed for characters above U+FFFF.

**Discoveries and limits.** An exception after the framework copy leaves a partial install that a retry refuses.

**Follow-ups** (task ids). INS-021, INS-022 (coordinator files them). RV-211 should read the same `[project] changelog` key.

## Implementation notes (worker)

## Integration notes (coordinator)
Merged with worker finish; check --full green, first pass. Reviewed the TOML writer fix (characters above U+FFFF), kept as a needed scope extension. Not verified: interactive TTY install, non-Linux git. Reachable: ravdo init <dir> --changelog PATH. Follow-ups: RV-216 RV-217 .
