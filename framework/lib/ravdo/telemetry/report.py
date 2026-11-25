"""Summaries of attempts joined with their task's folded outcomes."""

from collections import defaultdict

from . import prices, store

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


def attempt_cost(table: dict, attempt: dict) -> float | None:
    """Worker tokens at the worker model's price plus advisor tokens at each advisor model's."""
    parts = [(attempt.get("tokens", {}), str(attempt.get("model") or "unknown"))]
    parts += [(t, m) for m, t in (attempt.get("advisor") or {}).items()]
    costs = [prices.cost(table, tokens, model) for tokens, model in parts]
    return None if None in costs else sum(costs)


def advisor_tokens(attempt: dict) -> int:
    return sum(sum(t.values()) for t in (attempt.get("advisor") or {}).values())


def group_cost(table: dict, items: list[dict]):
    """Summed USD, or 'unknown' when any attempt used a model without a price."""
    costs = [attempt_cost(table, a) for a in items]
    return "unknown" if None in costs else round(sum(costs), 6)


SPLIT = ("model", "check", "tools", "idle")


def split_averages(items: list[dict]) -> dict:
    """Average minutes per time-split part over attempts with a time record; blank when none."""
    timed = [a["time"] for a in items if isinstance(a.get("time"), dict)]
    return {
        f"avg_{k}_minutes": (
            round(sum(t.get(f"{k}_s", 0) for t in timed) / len(timed) / 60, 1) if timed else None
        )
        for k in SPLIT
    }


CONTEXT = {
    "avg_context": "avg",
    "avg_peak_context": "peak",
    "avg_cache_read": "cache_read",
    "avg_cache_write": "cache_write",
}


def context_averages(items: list[dict]) -> dict:
    """Average tokens per attempt over attempts whose context logs each value; blank when none."""
    ctx = [a["context"] for a in items if isinstance(a.get("context"), dict)]
    out = {}
    for col, key in CONTEXT.items():
        vals = [c[key] for c in ctx if isinstance(c.get(key), int)]
        out[col] = round(sum(vals) / len(vals)) if vals else None
    return out


def period_deltas(rows: list[dict]) -> None:
    """context_delta: avg_context minus the last earlier period that has one; blank otherwise."""
    prev = None
    for row in rows:
        cur = row["avg_context"]
        row["context_delta"] = cur - prev if cur is not None and prev is not None else None
        prev = cur if cur is not None else prev


def summarize(db: store.AdapterStore, dim: str, rates: dict | None = None) -> list[dict]:
    table = prices.models() if rates is None else rates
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
                "tokens": sum(sum(a.get("tokens", {}).values()) + advisor_tokens(a) for a in items),
                "advisor_tokens": sum(advisor_tokens(a) for a in items),
                "cost_usd": group_cost(table, items),
                "avg_minutes": round(
                    sum(a.get("duration_s", 0) for a in items) / len(items) / 60, 1
                ),
                **split_averages(items),
                **context_averages(items),
                "accepted": f"{sum(decided)}/{len(decided)}",
                "avg_corrections": round(sum(fixes) / len(fixes), 2) if fixes else None,
                "regressions": sum(bool(o.get("regression")) for o in outs),
                "escalated": sum(bool(o.get("escalated_to")) for o in outs),
                "check_full": sum(bool(o.get("check_full")) for o in outs),
            }
        )
    if dim == "period":
        period_deltas(rows)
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
