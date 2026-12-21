---
id: decision-cdr-22
title: 'CDR-0022: A git commit -m value is message text for the attached-path rule'
date: '2026-12-19'
status: accepted
---

# CDR-0022: A git commit -m value is message text for the attached-path rule

Status: accepted

**Context.** RV-279: the attached-path rule (RV-258, CIR-0183) escalated `git commit -madd/remove` and `-am/x`, reading the message as a path. RV-279's criterion asked for them to be allowed while `git commit -F/etc/x` still escalates.
**Decision.** The rule reads one piece of option knowledge: in `git commit`, the value of `-m`, attached alone or at the end of a cluster of the known flag letters, is text, not a path. `-C`, `-c`, `-u` and `-F` values are still judged as paths. The exemption also applies under a configured allow rule such as `git`.
**Consequences.** This is the first loosening of the rule by option knowledge. If a future git gives one of the cluster letters a value, the list must change. Alternatives not taken: exempt any word with an `m` (would allow `-Fm/...`); model every value-taking option (wider than the task).
**Links.** RV-279, CIR-0209, CIR-0183, CDR-0015, RV-305. Evidence: git 2.47.3 sweep of 7814 lines, where no allowed line opened the outside file (strace); a seeded 4000-line differential, with 116 changes, all escalate to allow, all `git commit`.
**Update 2026-12-21.** RV-335: superseded by ADR-0008 once the human accepts it; until then this decision stands.
**Acceptance.** Accepted as built by the human 2026-12-16 (interactive decision during batch 10).
