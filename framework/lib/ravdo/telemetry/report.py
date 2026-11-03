"""Summaries of attempts joined with their task's folded outcomes."""

from collections import defaultdict

from . import store

DIMENSIONS = ("provider", "model", "effort", "category", "size", "period")


def fold_outcomes(db: store.AdapterStore) -> dict[str, dict]:
    out: dict[str, dict] = defaultdict(dict)
    for rec in db.load(store.OUTCOMES).values():
        out[rec["task"]][rec["signal"]] = rec["value"]
    return out


def key_of(attempt: dict, dim: str) -> str:
    if dim == "period":
        return (attempt.get("started") or "")[:7] or "unknown"
    return str(attempt.get(dim) or "unknown")


def summarize(db: store.AdapterStore, dim: str) -> list[dict]:
    outcomes = fold_outcomes(db)
    groups: dict[str, list[dict]] = defaultdict(list)
    for attempt in db.load(store.ATTEMPTS).values():
        groups[key_of(attempt, dim)].append(attempt)
    rows = []
    for key, items in sorted(groups.items()):
        outs = [outcomes.get(a["task"], {}) for a in items if a.get("task")]
        decided = [o["accepted"] for o in outs if "accepted" in o]
        fixes = [o["corrections"] for o in outs if "corrections" in o]
        rows.append(
            {
                dim: key,
                "attempts": len(items),
                "tokens": sum(sum(a.get("tokens", {}).values()) for a in items),
                "avg_minutes": round(
                    sum(a.get("duration_s", 0) for a in items) / len(items) / 60, 1
                ),
                "accepted": f"{sum(decided)}/{len(decided)}",
                "avg_corrections": round(sum(fixes) / len(fixes), 2) if fixes else None,
                "regressions": sum(bool(o.get("regression")) for o in outs),
                "escalated": sum(bool(o.get("escalated_to")) for o in outs),
                "check_full": sum(bool(o.get("check_full")) for o in outs),
            }
        )
    return rows


def timing_rows(db: store.AdapterStore) -> list[dict]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for rec in db.load(store.TIMINGS).values():
        groups[rec.get("name", "unknown")].append(rec)
    return [
        {
            "run": name,
            "count": len(v),
            "avg_s": round(sum(r["seconds"] for r in v) / len(v), 1),
            "failed": sum(not r.get("ok", True) for r in v),
        }
        for name, v in sorted(groups.items())
    ]


def table(rows: list[dict]) -> str:
    if not rows:
        return "  (no data)"
    cols = list(rows[0])
    cells = [[("-" if r[c] is None else str(r[c])) for c in cols] for r in rows]
    widths = [max(len(c), *(len(row[i]) for row in cells)) for i, c in enumerate(cols)]
    lines = ["  ".join(c.ljust(w) for c, w in zip(cols, widths, strict=False))]
    lines += ["  ".join(v.ljust(w) for v, w in zip(row, widths, strict=False)) for row in cells]
    return "\n".join(lines)
