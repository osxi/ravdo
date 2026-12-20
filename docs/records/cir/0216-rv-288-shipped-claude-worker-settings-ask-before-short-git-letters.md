---
id: doc-cir-216
title: 'CIR-0216: RV-288: shipped Claude worker settings ask before short git letters'
type: other
created_date: '2026-12-20'
---

# CIR-0216: RV-288: shipped Claude worker settings ask before short git letters

RV-288: shipped Claude worker settings ask before short git letters. The settings now prompt for `-e/-c/-t/-p/-S/-v/-n` of `commit` and `-f/-e/-i/-p` of `add`, alone or after one flag letter, so `git commit -ae -m x`, `git commit -n -m x` and `git add -f x` prompt; `git add src/a-f.py` does not. Verification as above. Limits as in Not verified and Deviations. Reachable: a new worker's `.claude/settings.local.json` is copied from this file at launch; installed projects get it on `upgrade`. Decisions: CDR-0015, CDR-0024 applied.

## Implementation notes (worker)

## Integration notes (coordinator)
