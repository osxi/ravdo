# Presets

Reading tier: worker (read when you author or change a preset).

A preset is a TOML file in `.ravdo/presets/<name>.toml` (or any path) holding a stack's starting
`ravdo.toml` values. `ravdo init` picks one and lays it between the defaults and your answers:
**defaults < preset < answers**. `--preset <name|path>` chooses it; without the flag the preset named
like the stack is used, else `generic` (with a note on stderr). `doctor` lists the bundled ones.

## Format

Ordinary `ravdo.toml` tables plus a `[preset]` table:

```toml
[preset]
name = "generic"           # matches the file name
description = "one line"
project_rules = "text"     # appended to a new AGENTS.md under Project rules
gate_wording = "text"      # appended after the rules

[commands]                 # a command is a non-empty string, or left out
test = "..."
[check]
jobs = ["lint", "test"]
[board]
lanes = ["core"]
[board.roadmap_categories]
EN = "engineering"
[hotspots.files]           # path = line budget
```

Rules, enforced by `presets.problems` on load and by `tests/test_presets.py` for every bundled preset:

- Only keys from `config.DEFAULTS` (plus any key under `board.roadmap_categories`, `hotspots.files`,
  `check.extra`, `commands.override` and the other free-form tables). Values match the default's type.
- Command strings (`[commands]`, `[check.extra]`) are non-empty or absent.
- Keys `init` always answers (`project.*`, `board.backend`, `policy.base_branch`,
  `policy.push_after_integrate`, `licensing.mode`, `ravdo.*`) are refused: the answer would win anyway.
- Project rules reach a new `AGENTS.md` only; an existing one belongs to the project.
