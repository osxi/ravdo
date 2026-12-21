---
id: decision-cdr-25
title: 'CDR-0025: A separate git commit -m value is message text for the outside-worktree rule'
date: '2026-12-20'
status: accepted
---

# CDR-0025: A separate git commit -m value is message text for the outside-worktree rule

Status: accepted

**Context.** RV-305: `git commit -m "/api returns 404"` was denied, because the outside-the-worktree rule read the message word as an absolute path. CDR-0022 already treats a `-m` value as message text, but only for the attached-path rule.
**Decision.** `worker approve` leaves the separate word after `git commit -m` (also `-am` and repeated `-m`) out of the outside-the-worktree check, only when every earlier option is known to take no value (letters `qsaiozh`; `--all`, `--quiet`, `--signoff`, `--allow-empty` and the `--no-edit` and dry-run forms). Any other option stops the scan, so `--author -m /etc/x` and `-F -m /etc/x` still deny. A message that starts with `-` or holds a glob is not exempt. Every other check still reads the word. `--message` forms are unchanged (RV-315).
**Consequences.** A second loosening by option knowledge: `-m /x`, `-m ../y` and `-m ~/x` are allowed, and with the worktree unknown `-m /x` is allowed instead of escalating. A git that gives one of the listed options a value would break it. Alternatives not taken: exempt any word after `-m` (lets `--author -m /etc/x` through); model every value-taking option (wider than the task).
**Links.** RV-305, CDR-0022, CIR-0209. Evidence: seeded 4000-line differential (36 changes, all on `git commit -m <word>` lines, none stricter); git 2.47.3 strace sweep of 400 newly allowed lines, 0 opened a canary file outside the repo.
**Update 2026-12-21.** RV-315 and RV-316 (CIR-0230) extend the decision, accepted by the human before merge (batch 12): the word after `git commit --message` and a whole `--message=..` word are message text too, and twelve more long options that take no value (`--allow-empty-message`, `--no-status`, `--include`, `--only`, `--reset-author`, `--no-gpg-sign` and others) may come before the message. 106 verdicts in a 16,000-line differential moved from deny to escalate; none got stricter.
**Update 2026-12-21.** RV-335: superseded by ADR-0008 once the human accepts it; until then this decision stands.
**Acceptance.** Accepted as built by the human 2026-12-21 (interactive decision at the end of batch 11). Evidence as in Links; RV-305 merged with check --full and CI green (CIR-0218).
