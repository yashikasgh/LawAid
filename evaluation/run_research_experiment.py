from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ai.security.privacy_gateway import sanitize_text
from evaluation.retrieval_metrics import aggregate_retrieval, ndcg_at_k, percentile, recall_at_k, reciprocal_rank
from evaluation.error_analysis import category_breakdown


def _tokens(text: str) -> list[str]:
    return re.findall(r"[\w]+", text.lower(), flags=re.UNICODE)


def _bm25(query: str, corpus: list[tuple[str, dict, str]], k: int, k1: float = 1.5, b: float = 0.75) -> list[dict]:
    """Dependency-free BM25 over corpus documents, collapsed to parent BNS sections."""
    qterms = set(_tokens(query))
    tokenized = [(doc_id, meta, text, _tokens(text)) for doc_id, meta, text in corpus]
    n = len(tokenized)
    if not n:
        return []
    avgdl = sum(len(toks) for _, _, _, toks in tokenized) / n or 1.0
    df = Counter(term for _, _, _, toks in tokenized for term in set(toks))
    scored = []
    for doc_id, meta, text, toks in tokenized:
        tf = Counter(toks)
        score = 0.0
        for term in qterms:
            if not tf[term]:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            denom = tf[term] + k1 * (1 - b + b * len(toks) / avgdl)
            score += idf * (tf[term] * (k1 + 1) / denom)
        if score > 0:
            scored.append((score, doc_id, meta, text))
    best_by_section: dict[str, tuple[float, str, dict]] = {}
    for score, doc_id, meta, _ in scored:
        section = str(meta.get("section", "")).strip()
        if section and (section not in best_by_section or score > best_by_section[section][0]):
            best_by_section[section] = (score, doc_id, meta)
    ordered = sorted(best_by_section.items(), key=lambda pair: (-pair[1][0], int(pair[0]) if pair[0].isdigit() else pair[0]))[:k]
    return [{"id": doc_id, "section": section, "score": values[0], "rank": rank,
             "title": values[2].get("title", ""), "retrieval_method": "research_bm25"}
            for rank, (section, values) in enumerate(ordered, 1) for doc_id in [values[1]]]


def _load_chroma_corpus(db_path: str | None = None, collection_name: str | None = None) -> list[tuple[str, dict, str]]:
    from ai.rag.retrieval.retrieve_bns import DB_PATH, COLLECTION_NAME
    import chromadb
    collection = chromadb.PersistentClient(path=db_path or DB_PATH).get_collection(collection_name or COLLECTION_NAME)
    data = collection.get(include=["documents", "metadatas"])
    return [(i, m or {}, d or "") for i, m, d in zip(data.get("ids", []), data.get("metadatas", []), data.get("documents", []))]


def _query_variants(clean_text: str, count: int, ner_enrichment: bool = True) -> list[str]:
    queries = [clean_text]
    if count > 1 and ner_enrichment:
        # Fixed rule-based enrichment keeps the E3 query transform reproducible
        # and independent of optional spaCy model installation.
        from ai.rag.ner.ner_extractor import CONTROLLED_OFFENCES
        lowered = clean_text.casefold()
        offences = [category for category, expressions in CONTROLLED_OFFENCES.items()
                    if any(re.search(r"(?<!\w)" + re.escape(expression.casefold()) + r"(?!\w)", lowered)
                           for expression in expressions)]
        if offences:
            queries.append(" ".join(str(x) for x in offences))
    return list(dict.fromkeys(q for q in queries if q))[:count]


def _reject_locked_test_cases(cases: list[dict[str, Any]]) -> None:
    locked = [str(case.get("case_id", "unknown")) for case in cases
              if str(case.get("split", "")).strip().casefold() == "locked_test"]
    if locked:
        raise RuntimeError("LOCKED_TEST_BLOCKED: locked test cases are not available to routine experiment runs.")


def run(config_path: Path, dataset_path: Path, output_dir: Path) -> dict[str, Any]:
    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    if config.get("generation_enabled"):
        raise ValueError("Research retrieval runner refuses generation_enabled=true; use a separately reviewed live runner.")
    method = config["retrieval_method"]
    chroma_db_path = config.get("chroma_db_path")
    chroma_collection = config.get("chroma_collection")
    if method == "cross_encoder" or config.get("reranking_method") == "cross_encoder":
        raise RuntimeError("BLOCKED: active LawAid source has no cross-encoder implementation.")
    if method not in {"bm25", "dense", "hybrid", "lexical", "exact"}:
        raise ValueError(f"Unsupported retrieval method: {method}")
    cases = [json.loads(line) for line in dataset_path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    _reject_locked_test_cases(cases)
    corpus = _load_chroma_corpus(chroma_db_path, chroma_collection) if method == "bm25" and cases else None
    retrieve = None
    get_last_retrieval_diagnostics = lambda: {"status": "not_run_empty_dataset"}
    if cases and method != "bm25":
        from ai.rag.retrieval.retrieve_bns import retrieve as active_retrieve, get_last_retrieval_diagnostics as active_diagnostics
        retrieve = active_retrieve
        get_last_retrieval_diagnostics = active_diagnostics
    rows = []
    for case in cases:
        case_id = str(case["case_id"])
        complaint_text = case.get("complaint_narrative", case.get("complaint_text", ""))
        clean = sanitize_text(complaint_text).get("sanitized_text", "")
        queries = _query_variants(clean, int(config.get("query_variants", 1)), bool(config.get("ner_enrichment", True)))
        started = time.perf_counter()
        all_items = []
        diagnostics = []
        for query in queries:
            try:
                if method == "bm25":
                    items = _bm25(query, corpus or [], int(config["top_k"]))
                elif config.get("require_ollama_embeddings"):
                    from evaluation.research_retrieval import retrieve_research
                    items = retrieve_research(
                        query, top_k=int(config["top_k"]), retrieval_mode=method,
                        db_path=str(chroma_db_path or ""),
                        collection_name=str(chroma_collection or "lawaid_research_nomic_v1"),
                        embedding_model=str(config.get("embedding_model")),
                        expected_dimension=int(config.get("expected_embedding_dimension", 768)),
                    )
                else:
                    from ai.rag.retrieval.retrieve_bns import DB_PATH, COLLECTION_NAME
                    items = retrieve(query, top_k=int(config["top_k"]), retrieval_mode=method,
                                     db_path=str(chroma_db_path or DB_PATH),
                                     collection_name=str(chroma_collection or COLLECTION_NAME),
                                     embedding_model=config.get("embedding_model"),
                                     require_ollama_embeddings=False)
                diagnostics.append(get_last_retrieval_diagnostics())
                for rank, item in enumerate(items, 1):
                    all_items.append({**item, "query": query, "rank": int(item.get("rank", rank))})
            except Exception as exc:
                # Exception text may echo user input; keep only a stable error class in artifacts.
                last_diag = get_last_retrieval_diagnostics()
                diagnostics.append({**last_diag, "status": "failed", "error_type": type(exc).__name__})
        # Deduplicate and order. RRF is explicitly the project's current section-level implementation.
        if config.get("reranking_method") == "rrf" and all_items:
            from ai.rag.retrieval.reranker import rerank_section_candidates
            fused = rerank_section_candidates(all_items, top_k=int(config.get("reranking_top_k", 20)), rrf_k=int(config.get("rrf_k", 60)))
            bonus_weight = float(config.get("similarity_bonus_weight", 0.1))
            for item in fused:
                best_similarity = float(item.get("best_similarity", 0.0))
                item["section_rrf_score"] = round(float(item.get("section_rrf_score", 0.0)) - 0.1 * best_similarity + bonus_weight * best_similarity, 6)
            fused.sort(key=lambda item: item.get("section_rrf_score", 0.0), reverse=True)
            ranked = [str(x.get("section", "")) for x in fused if x.get("section")]
            scores = [{"section": x.get("section"), "score": x.get("section_rrf_score")} for x in fused]
        else:
            by_section = {}
            for item in all_items:
                sec = str(item.get("section", ""))
                if sec and sec not in by_section:
                    by_section[sec] = item
            ordered = sorted(by_section.values(), key=lambda x: x.get("rank", 999))
            ranked = [str(x.get("section")) for x in ordered[:int(config.get("top_k", 20))]]
            scores = [{"section": x.get("section"), "score": x.get("distance", x.get("score"))} for x in ordered[:int(config.get("top_k", 20))]]
        elapsed = (time.perf_counter() - started) * 1000
        adjudicated = (
            case.get("annotation_status") == "adjudicated"
            and case.get("adjudication_status", "adjudicated") == "adjudicated"
        )
        raw_gold = case.get("gold_bns_sections", case.get("expected_supported", []))
        gold = [str(label.get("section_number", "")).strip() if isinstance(label, dict) else str(label).strip()
                for label in raw_gold] if adjudicated else []
        category = case.get("offence_category", case.get("primary_category", case.get("category", "pending")))
        status = "measured" if any(d.get("vector_status") in ("ollama_embeddings_active", "collection_embedding_active") for d in diagnostics) or method in {"bm25", "lexical", "exact"} else "unavailable"
        row = {"case_id": case_id, "category": category, "retrieval_status": status,
               "ranked_sections": ranked, "ranked_scores": scores, "gold_sections": gold,
               "annotation_status": case.get("annotation_status", "unannotated"), "retrieval_latency_ms": round(elapsed, 3),
               "retrieval_diagnostics": diagnostics, "error_class": None if all(d.get("status") != "failed" for d in diagnostics) else "retrieval_error"}
        relevant = row["gold_sections"]
        row.update({"recall_at_5": recall_at_k(ranked, relevant, 5), "recall_at_10": recall_at_k(ranked, relevant, 10),
                    "recall_at_20": recall_at_k(ranked, relevant, 20), "mrr": reciprocal_rank(ranked, relevant), "ndcg_at_10": ndcg_at_k(ranked, relevant, 10)})
        rows.append(row)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip() or "unavailable"
    latencies = [r["retrieval_latency_ms"] for r in rows]
    artifact = {"experiment_id": config["experiment_id"], "run_id": dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"),
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "config": config, "config_sha256": hashlib.sha256(config_path.read_bytes()).hexdigest(),
                "dataset_path": str(dataset_path.relative_to(ROOT)) if dataset_path.is_relative_to(ROOT) else dataset_path.name,
                "dataset_sha256": hashlib.sha256(dataset_path.read_bytes()).hexdigest(), "dataset_partition": dataset_path.parent.name,
                "code_commit": commit, "generation_enabled": False, "external_provider_calls": 0,
                "aggregate": {**aggregate_retrieval(rows), "latency_p50_ms": percentile(latencies, .5), "latency_p95_ms": percentile(latencies, .95), "category_breakdown": category_breakdown(rows)}, "cases": rows}
    output_dir.mkdir(parents=True, exist_ok=True)
    out = output_dir / f"{artifact['run_id']}_{config['experiment_id']}.json"
    out.write_text(json.dumps(artifact, indent=2, ensure_ascii=False), encoding="utf-8")
    csv_path = out.with_suffix(".csv")
    import csv
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["case_id", "category", "retrieval_status", "ranked_sections", "gold_sections", "recall_at_5", "recall_at_10", "recall_at_20", "mrr", "ndcg_at_10", "retrieval_latency_ms", "error_class"])
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "case_id": row["case_id"], "category": row["category"], "retrieval_status": row["retrieval_status"],
                "ranked_sections": json.dumps(row["ranked_sections"]), "gold_sections": json.dumps(row["gold_sections"]),
                "recall_at_5": row["recall_at_5"], "recall_at_10": row["recall_at_10"], "recall_at_20": row["recall_at_20"],
                "mrr": row["mrr"], "ndcg_at_10": row["ndcg_at_10"], "retrieval_latency_ms": row["retrieval_latency_ms"],
                "error_class": row["error_class"],
            })
    tracker_csv = ROOT / "evaluation" / "experiment_tracker.csv"
    tracker_csv.parent.mkdir(parents=True, exist_ok=True)
    with tracker_csv.open("a", encoding="utf-8", newline="") as handle:
        import csv
        csv.writer(handle).writerow([artifact["experiment_id"], artifact["run_id"], artifact["timestamp_utc"], str(config_path), artifact["dataset_sha256"], commit, str(out), artifact["aggregate"]["status"]])
    tracker_json = ROOT / "evaluation" / "experiment_tracker.json"
    prior = json.loads(tracker_json.read_text(encoding="utf-8")) if tracker_json.exists() else []
    prior.append({"experiment_id": artifact["experiment_id"], "run_id": artifact["run_id"], "timestamp_utc": artifact["timestamp_utc"], "config_path": str(config_path), "dataset_sha256": artifact["dataset_sha256"], "code_commit": commit, "artifact_path": str(out), "status": artifact["aggregate"]["status"]})
    tracker_json.write_text(json.dumps(prior, indent=2), encoding="utf-8")
    return {"artifact": str(out), "case_csv": str(csv_path), "aggregate": artifact["aggregate"]}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run generation-disabled LawAid retrieval experiment; logs case IDs/ranks, never complaint text.")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "evaluation" / "results")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.config, args.dataset, args.output_dir), indent=2))
    except RuntimeError as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}, indent=2))
        raise SystemExit(2)

if __name__ == "__main__":
    main()
