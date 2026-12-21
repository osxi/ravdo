---
id: doc-cir-220
title: 'CIR-0220: RV-306: shipped Claude worker settings prompt before a bare git commit'
type: other
created_date: '2026-12-20'
---

# CIR-0220: RV-306: shipped Claude worker settings prompt before a bare git commit

RV-306: the shipped Claude worker settings now prompt before exactly `git commit`, `git commit -a` and `git commit --all`, seen live in headless Claude 2.1.353. Codex rules are unchanged: a prefix rule cannot end a line, so prompting these would prompt commits that carry a message; documented. Other no-message spellings stay unlisted. Verification and limits as above. Decisions: CDR-0024 applied.

## Implementation notes (worker)

## Integration notes (coordinator)
