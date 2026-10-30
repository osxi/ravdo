"""Append-only JSONL store in telemetry/ (gitignored); the last line per id wins."""

import json
from datetime import datetime, timezone
from pathlib import Path

ATTEMPTS, OUTCOMES, TIMINGS = "attempts", "outcomes", "timings"


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Store:
    def __init__(self, root: Path):
        self.dir = root / "telemetry"

    def path(self, name: str) -> Path:
        return self.dir / f"{name}.jsonl"

    def load(self, name: str) -> dict[str, dict]:
        """id -> latest record. Unreadable lines are skipped, never fatal."""
        out: dict[str, dict] = {}
        try:
            text = self.path(name).read_text(encoding="utf-8")
        except OSError:
            return out
        for line in text.splitlines():
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if isinstance(rec, dict) and isinstance(rec.get("id"), str):
                out[rec["id"]] = rec
        return out

    def append(self, name: str, rec: dict) -> bool:
        """Append `rec` unless it equals the current record for its id. True when written."""
        if self.load(name).get(rec["id"]) == rec:
            return False
        self.dir.mkdir(parents=True, exist_ok=True)
        with self.path(name).open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, sort_keys=True, separators=(",", ":")) + "\n")
        return True
