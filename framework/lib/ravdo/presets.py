"""Presets: a stack's starting ravdo.toml values and project rules (PRE-001).

A preset is a TOML file in `presets/` (or any path): ordinary ravdo.toml tables plus a `[preset]`
table of metadata. `ravdo init` lays it between the defaults and the user's answers:
defaults < preset < answers. Format and authoring notes: docs/process/presets.md.
"""

import tomllib
from dataclasses import dataclass
from pathlib import Path

from . import config, config_shape

PRESET_DIR = Path(__file__).resolve().parents[2] / "presets"  # framework/presets (or .ravdo/)
META_KEYS = {
    "name": "the preset's name; matches the file name",
    "description": "one line for humans",
    "project_rules": "text appended to a new AGENTS.md under Project rules",
    "gate_wording": "text appended after the rules: what the stack's gates ask for",
}
# Tables whose sub-keys are chosen by the project, not fixed by DEFAULTS.
FREE_FORM = {"board.roadmap_categories"}
# Keys `ravdo init` always answers; a preset setting one would be overridden, so it is refused.
ANSWERED = {
    "ravdo.mode",
    "ravdo.protocol",
    "project.name",
    "project.prefix",
    "project.kind",
    "project.stack",
    "project.agents",
    "project.spelling",
    "board.backend",
    "policy.base_branch",
    "policy.push_after_integrate",
    "licensing.mode",
}
COMMAND_TABLES = {"commands", "commands.override", "check.extra"}  # values are command strings


class PresetError(Exception):
    """A preset that cannot be found, parsed or used."""


@dataclass
class Preset:
    name: str
    description: str
    config: dict  # ravdo.toml tables only (the [preset] table removed)
    project_rules: str = ""
    gate_wording: str = ""

    def rules(self) -> str:
        return "\n\n".join(t.strip() for t in (self.project_rules, self.gate_wording) if t.strip())


def known_keys() -> list[str]:
    """Dotted key paths a preset may set: the shape of config.DEFAULTS."""
    return config_shape.shape(config.DEFAULTS)


def free_form_prefixes() -> set[str]:
    """Tables whose keys are open: empty tables in DEFAULTS and FREE_FORM."""
    found = set(FREE_FORM)

    def walk(node: dict, path: str) -> None:
        for name, value in node.items():
            if isinstance(value, dict):
                if value:
                    walk(value, f"{path}{name}.")
                else:
                    found.add(f"{path}{name}")

    walk(config.DEFAULTS, "")
    return found


def _default(path: str):
    node = config.DEFAULTS
    for part in path.split("."):
        node = node[part]
    return node


def _type_problem(path: str, value, expected) -> str | None:
    if isinstance(expected, bool):
        ok = isinstance(value, bool)
    elif isinstance(expected, int):
        ok = isinstance(value, int) and not isinstance(value, bool)
    elif isinstance(expected, list):
        ok = isinstance(value, list) and all(
            type(v) is (type(expected[0]) if expected else str) for v in value
        )
    else:
        ok = isinstance(value, type(expected))
    return None if ok else f"{path}: expected {type(expected).__name__}, got {value!r}"


def _free_form_problem(table: str, name: str, value) -> str | None:
    path = f"{table}.{name}"
    if table in COMMAND_TABLES:
        if not isinstance(value, str) or not value.strip():
            return f"{path}: a command must be a non-empty string (or left out)"
    elif table == "hotspots.files":
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            return f"{path}: a line budget must be a positive integer"
    elif table == "board.roadmap_categories" and not isinstance(value, str):
        return f"{path}: a category label must be a string"
    return None


def problems(data: dict) -> list[str]:
    """Every reason `data` (a parsed preset) is not a valid preset; empty when it is valid."""
    out, known, free = [], set(known_keys()), free_form_prefixes()

    def walk(node: dict, prefix: str) -> None:
        table = prefix.rstrip(".")
        for name, value in node.items():
            path = f"{prefix}{name}"
            if path in ANSWERED:
                out.append(f"{path}: init answers this key; a preset cannot set it")
            elif table in free:  # a project-chosen key: only its value is checked
                if note := _free_form_problem(table, name, value):
                    out.append(note)
            elif path in free:
                if isinstance(value, dict):
                    walk(value, f"{path}.")
                else:
                    out.append(f"{path}: expected a table")
            elif path in known:
                if table == "commands":
                    note = _free_form_problem(table, name, value)
                else:
                    note = _type_problem(path, value, _default(path))
                if note:
                    out.append(note)
            elif isinstance(value, dict) and any(k.startswith(f"{path}.") for k in known):
                walk(value, f"{path}.")
            else:
                out.append(f"{path}: not a ravdo.toml key")

    meta = data.get("preset", {})
    if not isinstance(meta, dict):
        out.append("preset: expected a table")
        meta = {}
    for name, value in meta.items():
        if name not in META_KEYS:
            out.append(f"preset.{name}: not a preset key (known: {', '.join(META_KEYS)})")
        elif not isinstance(value, str):
            out.append(f"preset.{name}: expected a string")
    walk({k: v for k, v in data.items() if k != "preset"}, "")
    return out


def names() -> list[str]:
    return sorted(p.stem for p in PRESET_DIR.glob("*.toml")) if PRESET_DIR.is_dir() else []


def _path(ref: str) -> Path:
    if "/" in ref or ref.endswith(".toml"):
        return Path(ref).expanduser()
    if ref not in names():
        raise PresetError(f"unknown preset {ref!r}; bundled: {', '.join(names()) or 'none'}")
    return PRESET_DIR / f"{ref}.toml"


def load(ref: str) -> Preset:
    """A bundled preset by name or a preset file by path; PresetError when it is unusable."""
    path = _path(ref)
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except OSError as err:
        raise PresetError(f"cannot read preset {ref!r}: {err.strerror or err}") from None
    except tomllib.TOMLDecodeError as err:
        raise PresetError(f"preset {ref!r} is not valid TOML: {err}") from None
    found = problems(data)
    if found:
        raise PresetError(f"preset {ref!r} is invalid:\n  " + "\n  ".join(found))
    meta = dict(data.get("preset", {}))
    return Preset(
        name=meta.get("name", path.stem),
        description=meta.get("description", ""),
        config={k: v for k, v in data.items() if k != "preset"},
        project_rules=meta.get("project_rules", ""),
        gate_wording=meta.get("gate_wording", ""),
    )


def choose(stack: str, explicit: str | None) -> Preset:
    """The explicit preset (name or path), else the one named like the stack, else generic."""
    if explicit:
        return load(explicit)
    return load(stack if stack in names() else "generic")


def compose(baseline: dict, preset: dict, answers: dict) -> dict:
    """defaults < preset < answers: the tables to write to ravdo.toml.

    `baseline` holds the placeholders init always writes; config.load lays DEFAULTS under it."""
    return config.merge(config.merge(baseline, preset), answers)
