"""python-tool setup for a project with only pyproject.toml: install its dev dependencies.

    python dev_deps.py <interpreter name> [pip install args]

Installs [project].dependencies, the `dev` extra, the `dev` dependency group and
[tool.uv].dev-dependencies into the active virtual environment. The project itself is not built
or installed. pip gets plain requirements,
so this also works with a pip that has no --group. In a virtual environment without pip (as
`uv venv` creates it), `uv pip install` takes the same requirements and args. Exit 100 when
nothing dev is declared.
"""

import importlib.util
import os
import re
import shutil
import sys

NOTHING_DECLARED = 100


def normal(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def fail(message):
    print(f"python-tool: {message}", file=sys.stderr)
    sys.exit(2)


def requirements(data):
    """The requirement strings to install; empty when no dev requirements are declared."""
    project = data.get("project", {})
    own = normal(project.get("name", ""))
    extras = {normal(k): v for k, v in project.get("optional-dependencies", {}).items()}
    groups = {normal(k): v for k, v in data.get("dependency-groups", {}).items()}
    found, seen = [], set()

    def add(requirement):
        # "demo[docs]" inside demo means its own extras; pip would fetch "demo" from the index.
        match = re.match(r"\s*([A-Za-z0-9._-]+)\s*(?:\[([^\]]*)\])?", requirement)
        if not match or normal(match[1]) != own:
            found.append(requirement)
            return
        for name in filter(None, (part.strip() for part in (match[2] or "").split(","))):
            extra(normal(name))

    def extra(name):
        if ("extra", name) not in seen:
            seen.add(("extra", name))
            for requirement in extras.get(name, []):
                add(requirement)

    def group(name, path=()):
        if name in path:
            fail(f"dependency group '{name}' includes itself")
        if name not in groups:
            fail(f"pyproject.toml includes a dependency group it does not declare: '{name}'")
        for item in groups[name]:
            if isinstance(item, str):
                add(item)
            else:
                group(normal(item["include-group"]), (*path, name))

    extra("dev")
    if "dev" in groups:
        group("dev")
    for requirement in data.get("tool", {}).get("uv", {}).get("dev-dependencies", []):
        add(requirement)
    if not found:
        return []
    for requirement in project.get("dependencies", []):
        add(requirement)
    # The runtime dependencies go first; repeats are dropped.
    runtime = set(project.get("dependencies", []))
    return list(dict.fromkeys(sorted(found, key=lambda r: r not in runtime)))


def installer(interpreter):
    """The install command: pip, or uv for a virtual environment that has no pip."""
    # Outside a virtual environment pip stays, so nothing is installed there (CDR-0007).
    if importlib.util.find_spec("pip") or sys.prefix == sys.base_prefix:
        return [interpreter, "-m", "pip", "--require-virtualenv", "install"]
    if not shutil.which("uv"):
        fail("this virtual environment has no pip and uv is not on PATH; install one of them")
    return ["uv", "pip", "install", "--python", sys.executable]


def main(interpreter, args):
    try:
        import tomllib
    except ImportError:
        fail("reading dev dependencies from pyproject.toml needs Python 3.11 or newer")
    try:
        with open("pyproject.toml", "rb") as handle:
            data = tomllib.load(handle)
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as err:
        fail(f"pyproject.toml cannot be read: {err}")
    wanted = requirements(data)
    if not wanted:
        sys.exit(NOTHING_DECLARED)
    # pip ignores [tool.uv.sources], so it would take a same-named package from the index.
    sources = {normal(k): k for k in data.get("tool", {}).get("uv", {}).get("sources", {})}
    for requirement in wanted:
        name = re.match(r"\s*([A-Za-z0-9._-]*)", requirement)[1]
        if normal(name) in sources:
            fail(
                f"'{sources[normal(name)]}' has a [tool.uv.sources] entry that pip cannot "
                "follow; install uv, run `uv lock` and commit uv.lock"
            )
    command = [*installer(interpreter), *wanted, *args]
    if os.environ.get("PYTHON_TOOL_DRY"):
        print(" ".join(command))
        return
    os.execvp(command[0], command)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
