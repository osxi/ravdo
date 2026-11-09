---
id: doc-cir-50
title: 'CIR-0050: RV-73 A detected stack selects its preset'
type: other
created_date: '2026-11-08'
---

# CIR-0050: RV-73 A detected stack selects its preset

Status: done 2026-11-08 · Tasks: RV-73 · Decisions: none · Commits: coordinator on main

**Scope / outcome.** The behaviour was already in place: `install` calls `presets.choose(answers.stack, args.preset)`, which loads the preset named like the detected stack and falls back to generic. RV-16 built the mechanism and the rust and go presets landed after it. What was missing was an end-to-end test, which this task adds.

**Changes** (significant only). tests/test_install.py: the detected-Cargo test now asserts the rust preset's `commands.test`; a new test shows a directory with no marker gets the generic preset (stack generic, no stack commands, generic roadmap categories).

**Verification** Mutation check: with `choose` forced to generic, the rust assertion fails (`'' != 'cargo test'`); restored, the suite passes. check --full green (47s).

**Deviations.** No worker; done on main during Wave 2 because the code already existed.

**Discoveries and limits.** Stacks with markers but no preset (godot until RV-17, rails, python, node) still fall back to generic with a stderr note.

**Follow-ups** (task ids). None.
