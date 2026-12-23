# Credits

ravdo ships under the MIT license (see `LICENSE`). Its runtime uses only the Python standard
library.

## Development tools

Used to work on ravdo itself. They are not vendored, not shipped, and consuming projects never need
them.

- uv, by Astral, MIT or Apache-2.0: https://github.com/astral-sh/uv
- ruff, by Astral, MIT: https://github.com/astral-sh/ruff

## The default task board

ravdo does not vendor or ship it. The default board runs it through `npx`, at a pinned version,
here and in consuming projects.

- Backlog.md, by Alex Gavrilescu (MrLesk), MIT: https://github.com/MrLesk/Backlog.md

## Tools the presets fetch into a project

ravdo does not vendor or ship them. A preset downloads or runs them in a consuming project, on that
project's machine.

- GdUnit4 (Godot preset, `godot-tool setup`), by Mike Schulze, MIT:
  https://github.com/MikeSchulze/gdUnit4
- gdtoolkit (Godot preset, `lint` and `format`), by Pawel Lampe, MIT:
  https://github.com/Scony/godot-gdscript-toolkit

## Art

- Ravi, the ravdo mascot (`docs/assets/ravi.png`, `ravi-dark.png`): made for ravdo with AI tools.
