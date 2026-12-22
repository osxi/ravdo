# Credits

ravdo ships under the MIT license (see `LICENSE`). Its runtime uses only the Python standard
library.

## Development tools

Used to work on ravdo itself. They are not vendored, not shipped, and consuming projects never need
them.

- uv, by Astral, MIT or Apache-2.0: https://github.com/astral-sh/uv
- ruff, by Astral, MIT: https://github.com/astral-sh/ruff

## Tools the presets fetch into a project

ravdo does not vendor or ship them. A preset downloads or runs them in a consuming project, on that
project's machine.

- GdUnit4 (Godot preset, `godot-tool setup`), by Mike Schulze, MIT:
  https://github.com/MikeSchulze/gdUnit4
- gdtoolkit (Godot preset, `lint` and `format`), by Pawel Lampe, MIT:
  https://github.com/Scony/godot-gdscript-toolkit
