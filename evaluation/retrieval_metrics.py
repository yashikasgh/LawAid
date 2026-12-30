from __future__ import annotations

import math
from typing import Iterable, Sequence


def recall_at_k(ranked: Sequence[str], relevant: Iterable[str], k: int) -> float | None:
    targets = set(relevant)
    if not targets:
        return None
    return len(targets.intersection(ranked[:k])) / len(targets)


def reciprocal_rank(ranked: Sequence[str], relevant: Iterable[str]) -> float | None:
    targets = set(relevant)
    if not targets:
        return None
    return next((1.0 / rank for rank, item in enumerate(ranked, 1) if item in targets), 0.0)


def ndcg_at_k(ranked: Sequence[str], relevant: Iterable[str], k: int) -> float | None:
    targets = set(relevant)
    if not targets:
        return None
    dcg = sum((1.0 / math.log2(rank + 1)) for rank, item in enumerate(ranked[:k], 1) if item in targets)
    ideal_count = min(k, len(targets))
    idcg = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_count + 1))
    return dcg / idcg if idcg else None


def aggregate_retrieval(rows: Sequence[dict]) -> dict:
    result = {key: None for key in ("recall_at_5", "recall_at_10", "recall_at_20", "mrr", "ndcg_at_10")}
    measured = [r for r in rows if r.get("retrieval_status") == "measured"]
    usable = [r for r in measured if r.get("gold_sections")]
    if not usable:
        status = "N/A_no_adjudicated_gold" if measured else "N/A_no_measured_retrieval"
        return {**result, "n_scored": 0, "n_unlabeled_or_unavailable": len(rows), "n_measured": len(measured), "status": status}
    for metric in result:
        vals = [r[metric] for r in usable if r.get(metric) is not None]
        result[metric] = sum(vals) / len(vals) if vals else None
    return {**result, "n_scored": len(usable), "n_unlabeled_or_unavailable": len(rows) - len(usable), "n_measured": len(measured), "status": "measured"}


def percentile(values: Sequence[float], fraction: float) -> float | None:
    if not values:
        return None
    vals = sorted(values)
    return vals[max(0, math.ceil(fraction * len(vals)) - 1)]
