---
id: decision-cdr-27
title: 'CDR-0027: Keep the later-word git ask rules and accept over-prompting on lines Claude Code matches whole'
date: '2026-12-21'
status: accepted
---

# CDR-0027: Keep the later-word git ask rules and accept over-prompting on lines Claude Code matches whole

Status: accepted

**Context.** RV-317: workers were prompted by the shipped Claude git ask rules (`git commit * -p*`, `git add *--for*`) on text after the git command. Live probes (Claude Code 2.1.353, headless haiku) showed that Claude Code usually applies the rules to each command of a line, without a quoted heredoc body. On lines with `${…}`, `$'…'` or a `{ …; }` group it matches the whole string, so `*` crosses `;` and newlines into later commands.
**Decision.** Keep the later-word ask rules and accept over-prompting on lines Claude Code matches whole. Workers avoid it by running git as its own call.
**Consequences.** A git line with `${…}`, `$'…'` or `{ …; }` can prompt on later text. In `default` mode any redirect to a file prompts by itself, whatever the rules. Alternatives not taken: keep only first-word forms, or drop the short-letter rules (`git commit -m x -p` and `git add x -f` would run unprompted); judge in a hook (not tried). Follow-up RV-323 (PRC-146, needs-decision).
**Links.** RV-317, CIR-0226, CDR-0015, CDR-0024, RV-323. Evidence: the probe tables in CIR-0226's handoff.
**Update 2026-12-21.** RV-335: superseded by ADR-0008 once the human accepts it; until then this decision stands.
**Acceptance.** Accepted by the human 2026-12-21 (interactive decision during batch 12): keep the rules and accept the extra prompts. RV-323 closed as decided, won't do. Evidence as in Links; RV-317 merged with check --full and CI green (CIR-0226).
