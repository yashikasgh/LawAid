from __future__ import annotations

from evaluation.retrieval_metrics import percentile


def summarize_latency(samples_ms: list[float]) -> dict:
    return {"n": len(samples_ms), "p50_ms": percentile(samples_ms, .5), "p95_ms": percentile(samples_ms, .95)}
