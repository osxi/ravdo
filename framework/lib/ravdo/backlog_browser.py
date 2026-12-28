"""Advisory check for a browser board still running another Backlog.md version."""

import http.client
import json
import re
import time

from . import config

TIMEOUT = 0.05
BUDGET = 0.2
MAX_BODY = 16384


def _settings(cfg: config.Config) -> tuple[str, int]:
    """The two top-level YAML scalars we need; no CLI, dependency or config writes."""
    text = (cfg.workflow / "backlog/config.yml").read_text(encoding="utf-8")
    values = {}
    scalar = r"""(?:"(?:\\.|[^"\\])*"|'(?:''|[^'])*'|[^#'"\n]+?)"""
    for key, value in re.findall(
        rf"^(project_name|default_port):[ \t]*({scalar})[ \t]*(?:#.*)?$", text, re.M
    ):
        value = value.strip()
        if value.startswith('"'):
            value = json.loads(value)
        elif value.startswith("'"):
            value = value[1:-1].replace("''", "'")
        values[key] = value
    port = int(values.get("default_port", "6420"))
    if not 1 <= port <= 65535:
        raise ValueError("invalid browser port")
    return values.get("project_name", ""), port


def _fetch(port: int, path: str, timeout: float) -> dict:
    """Direct loopback HTTP: no environment proxy, redirects, or unbounded body."""
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError("not a browser API response")
        body = response.read(MAX_BODY + 1)
        if len(body) > MAX_BODY:
            raise ValueError("browser API response too large")
        return json.loads(body)
    finally:
        connection.close()


def warning(project: config.Project, *, ports=None, fetch=None) -> str | None:
    """Full advice, or silence. At most three nearby ports and a shared short budget.

    `ports` and `fetch(port, path, timeout)` let tests avoid the user's running board.
    This never stops a server or changes a command's status.
    """
    try:
        cfg = config.of(project)
        if cfg.get("board", "backend") not in (None, "", "backlog-md"):
            return None
        name, port = _settings(cfg)
        if not name:
            return None
        pinned = cfg.get("board", "backlog_version")
        ports = range(port, min(port + 3, 65536)) if ports is None else ports
        fetch = fetch or _fetch
        deadline = time.monotonic() + BUDGET

        def read(port, path):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError
            return fetch(port, path, min(TIMEOUT, remaining))

        for port in ports:
            if time.monotonic() >= deadline:
                break
            try:
                settings = read(port, "/api/config")
                if not isinstance(settings, dict) or settings.get("projectName") != name:
                    continue
                result = read(port, "/api/version")
                version = result.get("version") if isinstance(result, dict) else None
                if (
                    isinstance(version, str)
                    and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][\w.-]+)?", version)
                    and version != pinned
                ):
                    return (
                        f"browser board on port {port} runs Backlog.md {version}; "
                        f"this project pins {pinned}. Stop it with Ctrl-C in its terminal, "
                        "then restart with `.ravdo/ravdo backlog browser` "
                        f"(use `--port {port}` to keep this port)."
                    )
            except (OSError, ValueError, http.client.HTTPException):
                continue
    except (OSError, ValueError, TypeError):
        pass  # unreadable/unsupported config is not a board failure
    return None
