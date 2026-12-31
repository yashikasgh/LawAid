"""Create a new section-level Step 4C exploratory run.

Uses existing LawAid BM25/retrieval/query-expansion/RRF behavior. E1 is reused
from the preserved Step 4 output because it already has 20 unique sections in
all eight cases. No gold labels are loaded.
"""
from __future__ import annotations

import csv
import hashlib
import json
import statistics
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import chromadb
import ollama

ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = ROOT / "evaluation/results/lawaid_e1_e4_exploratory"
SNAPSHOT_DB = ROOT / "evaluation/data/chroma_lawaid_step4_exploratory_v1"
COLLECTION_NAME = "lawaid_step4_exploratory_v1"
E1_FILE = OUT_ROOT / "e1_bm25_rankings.jsonl"
E1_LATENCY_FILE = OUT_ROOT / "latency_metrics.csv"
E1_MANIFEST = OUT_ROOT / "exploratory_experiment_manifest.json"
STEP4B_DIR = OUT_ROOT / "step4b_20261230T202830007972Z"
STEP4B_MANIFEST = STEP4B_DIR / "step4b_manifest.json"
STEP4B_FILES = {"E2": STEP4B_DIR / "e2_dense_rankings.jsonl",
                "E3": STEP4B_DIR / "e3_multiquery_rrf_rankings.jsonl",
                "E4": STEP4B_DIR / "e4_hybrid_rrf_rankings.jsonl"}
PACKETS = [ROOT / "evaluation/datasets/pilot_annotation/annotator_1_v2.jsonl",
           ROOT / "evaluation/datasets/pilot_annotation/annotator_2_v2.jsonl"]
PACKET_SHA = "d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a"
MODEL = "nomic-embed-text:latest"
DIGEST = "0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f"
DIMENSION = 768
SNAPSHOT_SHA = "eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e"
DEPTHS = (60, 100, 200, 536)
CONFIG_PATHS = {"E1": ROOT / "evaluation/configs/e1_bm25.json",
                "E2": ROOT / "evaluation/configs/e2_dense.json",
                "E3": ROOT / "evaluation/configs/e3_multiquery_rrf.json",
                "E4": ROOT / "evaluation/configs/e4_hybrid_rrf.json"}
ACTIVE_RUN_DIR: Path | None = None
ACTIVE_CONTEXT: dict[str, Any] = {"phase": "startup"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record_digest(data: dict[str, Any]) -> str:
    h = hashlib.sha256()
    rows = []
    for i, item_id in enumerate(data["ids"]):
        rows.append({"id": str(item_id), "document": data["documents"][i] or "",
                     "metadata": data["metadatas"][i] or {},
                     "embedding": [float(v) for v in data["embeddings"][i]]})
    for row in sorted(rows, key=lambda x: x["id"]):
        h.update(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()


def jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def verify_inputs() -> tuple[list[dict[str, Any]], Any, dict[str, str]]:
    packets = [jsonl(p) for p in PACKETS]
    packet_hashes = {p.name: sha(p) for p in PACKETS}
    if any(v != PACKET_SHA for v in packet_hashes.values()) or packets[0] != packets[1] or len(packets[0]) != 8:
        raise RuntimeError("v2 packet mismatch or hash check failed")
    ids = [r["case_id"] for r in packets[0]]
    if ids != ["PILOT-001", "PILOT-002", "PILOT-003", "PILOT-004", "PILOT-006", "PILOT-008", "PILOT-010", "PILOT-011"]:
        raise RuntimeError("Unexpected v2 case IDs")
    for row in packets[0]:
        for key in ("applicable_provisions", "uncertainty_notes", "insufficient_information", "alternative_interpretations"):
            if row.get(key) is not None:
                raise RuntimeError("Annotation fields must remain blank")
    e1 = jsonl(E1_FILE)
    if [x.get("case_id") for x in e1] != ids:
        raise RuntimeError("E1 output case IDs differ from v2 case IDs")
    for row in e1:
        secs = [str(x.get("section_id", "")) for x in row.get("section_top20", [])]
        if len(secs) != 20 or len(set(secs)) != 20:
            raise RuntimeError(f"E1 does not already contain 20 unique sections for {row.get('case_id')}")
    manifest = json.loads(STEP4B_MANIFEST.read_text(encoding="utf-8"))
    if manifest.get("snapshot_record_content_sha256") != SNAPSHOT_SHA or manifest.get("model_digest") != DIGEST:
        raise RuntimeError("Step 4B manifest snapshot/model pin mismatch")
    client = chromadb.PersistentClient(path=str(SNAPSHOT_DB))
    collection = client.get_collection(COLLECTION_NAME, embedding_function=None)
    data = collection.get(include=["documents", "metadatas", "embeddings"])
    sections = {str(m.get("section", "")).strip() for m in data["metadatas"]}
    sections.discard("")
    dims = {len(v) for v in data["embeddings"]}
    actual_digest = record_digest(data)
    if len(data["ids"]) != 536 or len(sections) != 358 or dims != {DIMENSION} or actual_digest != SNAPSHOT_SHA:
        raise RuntimeError(f"Snapshot mismatch records={len(data['ids'])}, sections={len(sections)}, dimensions={sorted(dims)}, hash={actual_digest}")
    meta = collection.metadata or {}
    if meta.get("embedding_model_identifier") != MODEL or meta.get("embedding_model_digest") != DIGEST or int(meta.get("embedding_dimension", -1)) != DIMENSION:
        raise RuntimeError("Snapshot collection metadata model/digest/dimension mismatch")
    return packets[0], collection, packet_hashes


def best_document(items: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not items:
        return None
    return min(items, key=lambda x: (int(x.get("rank", 10**9)), float(x.get("distance", float("inf")))))


def normalize_section_candidates(candidates: Iterable[dict[str, Any]], limit: int = 20
                                 ) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Materialize once, preserve first-ranked occurrence, and expose all/limited unique rows."""
    materialized = list(candidates)
    by_section: dict[str, dict[str, Any]] = {}
    for item in materialized:
        section = str(item.get("section", "")).strip()
        if section and section not in by_section:
            by_section[section] = item
    unique = list(by_section.values())
    return materialized, unique, unique[:limit]


def section_counts_by_method(rows: Iterable[dict[str, Any]], case_id: str,
                             methods: Iterable[str]) -> list[int]:
    """Materialize a possibly lazy row source once before counting requested methods."""
    stable_rows = list(rows)
    return [sum(1 for row in stable_rows
                if row.get("case_id") == case_id and row.get("method") == method)
            for method in methods]


def method_stage(method: str, cases: list[dict[str, Any]], depth: int, local: Any,
                 retrieve_research: Any, variants_fn: Any, sanitize_text: Any,
                 rerank_section_candidates: Any) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rows, docs_rows = [], []
    config = json.loads(CONFIG_PATHS[method].read_text(encoding="utf-8-sig"))
    for case in cases:
        case_id = case["case_id"]
        current_method = method
        current_depth = depth
        phase = "query_generation"
        clean = sanitize_text(case["complaint_narrative"]).get("sanitized_text", "")
        variants = variants_fn(clean, 2, True) if method == "E3" else [clean]
        all_candidates: list[dict[str, Any]] = []
        query_records = []
        started = time.perf_counter()
        try:
            for query_index, query in enumerate(variants, 1):
                phase = "retrieval"
                call_start = time.perf_counter()
                retrieved = retrieve_research(query, top_k=depth,
                    retrieval_mode=config["retrieval_method"], db_path=SNAPSHOT_DB,
                    collection_name=COLLECTION_NAME, embedding_model=MODEL,
                    expected_dimension=DIMENSION, ollama_client=local)
                call_ms = (time.perf_counter() - call_start) * 1000
                from ai.rag.retrieval.retrieve_bns import get_last_retrieval_diagnostics
                diag = get_last_retrieval_diagnostics()
                keyed = []
                for rank, item in enumerate(retrieved, 1):
                    candidate = {**item, "query": f"variant-{query_index}", "rank": int(item.get("rank", rank))}
                    keyed.append(candidate)
                    all_candidates.append(candidate)
                query_records.append({"variant_index": query_index, "candidate_count": len(keyed),
                    "latency_ms": round(call_ms, 3), "diagnostics": diag,
                    "document_candidates": [{k: v for k, v in item.items()
                        if k not in {"text", "target_clause_text", "clauses"}} for item in keyed]})
            if method == "E3":
                phase = "rrf_fusion"
                section_rows = rerank_section_candidates(all_candidates, top_k=None,
                                                          rrf_k=int(config["rrf_k"]))
                aggregation = f"existing_section_level_rrf_k{int(config['rrf_k'])}_similarity_bonus_0.1"
            else:
                phase = "section_deduplication"
                all_candidates, section_rows, _ = normalize_section_candidates(all_candidates, limit=20)
                aggregation = "first_best_occurrence_in_existing_method_rank_order"
            if method != "E3":
                section_rows.sort(key=lambda x: int(x.get("rank", 10**9)))
            phase = "section_output"
            final = []
            for section_item in section_rows:
                section = str(section_item.get("section", "")).strip()
                if not section or any(x["section_id"] == section for x in final):
                    continue
                occurrences = section_item.get("clauses", []) if method == "E3" else [section_item]
                source = best_document(occurrences) or section_item
                score = (section_item.get("section_rrf_score") if method == "E3"
                         else source.get("score", source.get("distance")))
                final.append({"method": method, "case_id": case_id, "section_id": section,
                    "section_heading": section_item.get("title", source.get("title", "")),
                    "final_section_rank": len(final) + 1,
                    "original_document_id": source.get("id", source.get("document_id", "")),
                    "original_document_rank": source.get("rank"),
                    "original_retrieval_score": score,
                    "original_distance": source.get("distance"),
                    "section_aggregation_method": aggregation,
                    "candidate_fetch_depth_per_query_list": depth,
                    "unique_sections_retrieved": len({str(x.get("section", "")).strip() for x in section_rows if str(x.get("section", "")).strip()}),
                    "query_occurrences": section_item.get("query_occurrences"),
                    "candidate_sources": sorted({str(x.get("retrieval_method", "unknown")) for x in occurrences})})
                if len(final) == 20:
                    break
            elapsed = (time.perf_counter() - started) * 1000
            unique_section_total = len({str(x.get("section", "")).strip() for x in section_rows
                                        if str(x.get("section", "")).strip()})
            rows.append({"method": method, "case_id": case_id, "status": "completed",
                "candidate_fetch_depth": depth, "candidate_count": len(all_candidates),
                "unique_sections": unique_section_total, "top20_complete": len(final) == 20,
                "total_latency_ms": round(elapsed, 3), "query_records": query_records,
                "section_rankings": final, "external_llm_calls": 0,
                "relevance_metrics": "N/A_NO_ADJUDICATED_GOLD"})
            for item in all_candidates:
                docs_rows.append({"method": method, "case_id": case_id,
                    "query_variant": item.get("query"), "document_id": item.get("id"),
                    "section_id": str(item.get("section", "")), "section_heading": item.get("title", ""),
                    "document_rank_within_query": item.get("rank"),
                    "original_retrieval_score": item.get("score", item.get("distance")),
                    "distance": item.get("distance"), "retrieval_channel": item.get("retrieval_method"),
                    "candidate_fetch_depth": depth})
        except Exception as exc:
            full_traceback = traceback.format_exc()
            ACTIVE_CONTEXT.update({"method": current_method, "case_id": case_id,
                                   "candidate_depth": current_depth, "phase": phase,
                                   "error_type": type(exc).__name__})
            rows.append({"method": method, "case_id": case_id, "status": "failed",
                "candidate_fetch_depth": depth, "candidate_count": len(all_candidates),
                "unique_sections": 0, "top20_complete": False,
                "total_latency_ms": round((time.perf_counter() - started) * 1000, 3),
                "query_records": query_records, "section_rankings": [],
                "error_type": type(exc).__name__, "error": str(exc),
                "failure_phase": phase, "traceback": full_traceback,
                "relevance_metrics": "N/A_NO_ADJUDICATED_GOLD"})
            for item in all_candidates:
                docs_rows.append({"method": method, "case_id": case_id,
                    "query_variant": item.get("query"), "document_id": item.get("id"),
                    "section_id": str(item.get("section", "")), "section_heading": item.get("title", ""),
                    "document_rank_within_query": item.get("rank"),
                    "original_retrieval_score": item.get("score", item.get("distance")),
                    "distance": item.get("distance"), "retrieval_channel": item.get("retrieval_method"),
                    "candidate_fetch_depth": depth})
            if isinstance(exc, TypeError):
                raise
    return rows, docs_rows


def main() -> int:
    cases, collection, packet_hashes = verify_inputs()
    local = ollama.Client(host="http://127.0.0.1:11434", timeout=60.0)
    listed = local.list()
    found = next((m for m in (getattr(listed, "models", []) or []) if getattr(m, "model", None) == MODEL), None)
    if getattr(found, "digest", None) != DIGEST:
        raise RuntimeError("Local Ollama model absent or digest mismatch")
    test = local.embed(model=MODEL, input="Step 4C local dimension verification")
    vectors = getattr(test, "embeddings", []) or []
    if len(vectors) != 1 or len(vectors[0]) != DIMENSION:
        raise RuntimeError("Local embedding test did not return one 768-dimensional vector")

    from ai.security.privacy_gateway import sanitize_text
    from ai.rag.retrieval.reranker import rerank_section_candidates
    from evaluation.run_research_experiment import _query_variants
    from evaluation.research_retrieval import retrieve_research

    run_id = datetime.now(timezone.utc).strftime("step4c_section_top20_%Y%m%dT%H%M%S%fZ")
    out = OUT_ROOT / run_id
    out.mkdir(parents=False, exist_ok=False)
    global ACTIVE_RUN_DIR, ACTIVE_CONTEXT
    ACTIVE_RUN_DIR = out
    ACTIVE_CONTEXT = {"phase": "run_setup", "run_id": run_id}
    protected_files = [E1_FILE, E1_LATENCY_FILE, E1_MANIFEST, STEP4B_MANIFEST,
                       *STEP4B_FILES.values(), PACKETS[0], PACKETS[1]]
    protected_hashes = {str(p.relative_to(ROOT)): sha(p) for p in protected_files}
    e1_rows = jsonl(E1_FILE)
    section_rows: list[dict[str, Any]] = []
    document_rows: list[dict[str, Any]] = []
    depth_rows: list[dict[str, Any]] = []
    latency_rows: list[dict[str, Any]] = []
    all_method_rows: dict[str, list[dict[str, Any]]] = {m: [] for m in ("E1", "E2", "E3", "E4")}
    used_depths: list[int] = []

    # E1 is already a 20-unique-section BM25 output. Reuse it without invoking BM25.
    e1_by_id = {r["case_id"]: r for r in e1_rows}
    for case_id in [r["case_id"] for r in cases]:
        row = e1_by_id[case_id]
        current = []
        docs = row.get("raw_top20", [])
        by_id = {str(item.get("section", "")): item for item in docs}
        for original in row["section_top20"]:
            sid = str(original["section_id"])
            source = by_id.get(sid, {})
            current.append({"method": "E1", "case_id": case_id, "section_id": sid,
                "section_heading": original.get("title", ""), "final_section_rank": int(original["rank"]),
                "original_document_id": original.get("document_id", source.get("id", "")),
                "original_document_rank": original.get("rank", source.get("rank")),
                "original_retrieval_score": original.get("bm25_score", source.get("score")),
                "original_distance": None, "section_aggregation_method": "preserved_existing_e1_bm25_section_collapse",
                "candidate_fetch_depth_per_query_list": "N/A_REUSED_EXISTING_TOP20_SECTIONS",
                "unique_sections_retrieved": len(row["section_top20"]), "query_occurrences": 1,
                "candidate_sources": ["research_bm25"]})
        section_rows.extend(current)
        all_method_rows["E1"].append({"method": "E1", "case_id": case_id, "status": "reused_existing",
            "candidate_fetch_depth": "N/A_REUSED_EXISTING_TOP20_SECTIONS", "unique_sections": len(current),
            "top20_complete": len(current) == 20, "total_latency_ms": row.get("total_method_ms"), "section_rankings": current})
        for item in docs:
            document_rows.append({"method": "E1", "case_id": case_id, "query_variant": "original",
                "document_id": item.get("id"), "section_id": str(item.get("section", "")),
                "section_heading": item.get("title", ""), "document_rank_within_query": item.get("rank"),
                "original_retrieval_score": item.get("score"), "distance": None,
                "retrieval_channel": "research_bm25", "document_rank_semantics": "preserved_existing_section_collapsed_bm25_output",
                "candidate_fetch_depth": "N/A_REUSED_EXISTING_TOP20_SECTIONS"})
        latency_rows.append({"method": "E1", "case_id": case_id, "status": "reused_existing_no_rerun",
            "candidate_fetch_depth": "N/A_REUSED_EXISTING_TOP20_SECTIONS", "total_latency_ms": row.get("total_method_ms"),
            "query_calls": 0, "unique_sections": len(current), "top20_complete": len(current) == 20})

    stage_runs: dict[str, dict[str, Any]] = {}
    final_rows_by_method: dict[str, list[dict[str, Any]]] = {"E2": [], "E3": [], "E4": []}
    for depth in DEPTHS:
        used_depths.append(depth)
        stage_runs[str(depth)] = {}
        stage_all_ok = True
        for method in ("E2", "E3", "E4"):
            ACTIVE_CONTEXT.update({"method": method, "case_id": "all_cases",
                                   "candidate_depth": depth, "phase": "method_stage"})
            rows, docs = method_stage(method, cases, depth, local, retrieve_research,
                                      _query_variants, sanitize_text, rerank_section_candidates)
            stage_runs[str(depth)][method] = rows
            # Keep each stage's candidates document-level so the selected final stage remains auditable.
            for row in rows:
                depth_rows.append({"method": method, "case_id": row["case_id"],
                    "candidate_depth": depth, "raw_candidate_count": row.get("candidate_count", 0),
                    "unique_section_count": row.get("unique_sections", 0),
                    "top20_complete": row.get("top20_complete", False), "status": row["status"]})
            if len(rows) != 8 or not all(r.get("top20_complete") for r in rows):
                stage_all_ok = False
            if depth == DEPTHS[-1] or (depth == DEPTHS[0] and stage_all_ok):
                final_rows_by_method[method] = rows
                for row in rows:
                    for item in row.get("section_rankings", []):
                        section_rows.append(item)
                    latency_rows.append({"method": method, "case_id": row["case_id"],
                        "status": row["status"], "candidate_fetch_depth": depth,
                        "total_latency_ms": row.get("total_latency_ms", "N/A"),
                        "query_calls": len(row.get("query_records", [])),
                        "unique_sections": row.get("unique_sections", 0),
                        "top20_complete": row.get("top20_complete", False)})
                if row.get("status") == "completed":
                    pass
        if stage_all_ok:
            break
        if any(r.get("status") == "failed" for m in stage_runs[str(depth)].values() for r in m):
            break
    # If the policy exhausted or stopped after a hard error, final outputs use the deepest stage actually run.
    deepest = max((int(k) for k in stage_runs), default=60)
    if deepest != DEPTHS[0] or not all(final_rows_by_method[m] for m in ("E2", "E3", "E4")):
        final_rows_by_method = stage_runs[str(deepest)]
        # Remove any earlier stage's E2-E4 section rows and retain only the selected terminal stage.
        section_rows = [r for r in section_rows if r.get("method") == "E1"]
        latency_rows = [r for r in latency_rows if r.get("method") == "E1"]
        for method, rows in final_rows_by_method.items():
            for row in rows:
                section_rows.extend(row.get("section_rankings", []))
                latency_rows.append({"method": method, "case_id": row["case_id"], "status": row["status"],
                    "candidate_fetch_depth": deepest, "total_latency_ms": row.get("total_latency_ms", "N/A"),
                    "query_calls": len(row.get("query_records", [])), "unique_sections": row.get("unique_sections", 0),
                    "top20_complete": row.get("top20_complete", False)})
    # Document-level rows are regenerated for the selected depth so earlier-depth candidates stay in depth comparison only.
    for method in ("E2", "E3", "E4"):
        config = json.loads(CONFIG_PATHS[method].read_text(encoding="utf-8-sig"))
        for case in cases:
            query_text = sanitize_text(case["complaint_narrative"]).get("sanitized_text", "")
            queries = _query_variants(query_text, 2, True) if method == "E3" else [query_text]
            row = next(x for x in final_rows_by_method[method] if x["case_id"] == case["case_id"])
            # Candidate rows are recovered from the recorded individual query outputs retained below.
            for qidx, query_record in enumerate(row.get("query_records", []), 1):
                items = query_record.get("document_candidates", [])
                for item in items:
                    document_rows.append({"method": method, "case_id": case["case_id"],
                        "query_variant": f"variant-{qidx}", "document_id": item.get("id"),
                        "section_id": str(item.get("section", "")), "section_heading": item.get("title", ""),
                        "document_rank_within_query": item.get("rank"),
                        "original_retrieval_score": item.get("score", item.get("distance")),
                        "distance": item.get("distance"), "retrieval_channel": item.get("retrieval_method"),
                        "candidate_fetch_depth": deepest})

    (out / "section_level_rankings.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in section_rows), encoding="utf-8")
    (out / "document_level_rankings.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in document_rows), encoding="utf-8")
    with (out / "candidate_depth_comparison.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "case_id", "candidate_depth", "raw_candidate_count", "unique_section_count", "top20_complete", "status"])
        writer.writeheader(); writer.writerows(depth_rows)
    with (out / "section_coverage_matrix.csv").open("w", newline="", encoding="utf-8") as f:
        fields = ["case_id", "E1_unique_sections", "E2_unique_sections", "E3_unique_sections", "E4_unique_sections", "E1_complete", "E2_complete", "E3_complete", "E4_complete"]
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader()
        for case in cases:
            cid = case["case_id"]
            values = {m: next((r for r in all_method_rows[m] if r["case_id"] == cid), None) for m in ("E1",)}
            values.update({m: next((r for r in final_rows_by_method[m] if r["case_id"] == cid), None) for m in ("E2", "E3", "E4")})
            writer.writerow({"case_id": cid, **{f"{m}_unique_sections": len(values[m].get("section_rankings", [])) for m in values},
                **{f"{m}_complete": len(values[m].get("section_rankings", [])) == 20 for m in values}})
    # Ranking overlap is descriptive set overlap only; no relevance judgement.
    by_case_method = {(x["method"], x["case_id"]): x for x in section_rows}
    with (out / "ranking_overlap.csv").open("w", newline="", encoding="utf-8") as f:
        fields = ["case_id", "method_a", "method_b", "top5_intersection", "top5_union", "top5_jaccard", "top10_intersection", "top10_union", "top10_jaccard"]
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader()
        import itertools
        for case in cases:
            cid = case["case_id"]
            for a, b in itertools.combinations(("E1", "E2", "E3", "E4"), 2):
                aa = [x["section_id"] for x in section_rows if x.get("case_id") == cid and x.get("method") == a]
                bb = [x["section_id"] for x in section_rows if x.get("case_id") == cid and x.get("method") == b]
                row = {"case_id": cid, "method_a": a, "method_b": b}
                for k in (5, 10):
                    sa, sb = set(aa[:k]), set(bb[:k]); inter = len(sa & sb); union = len(sa | sb)
                    row[f"top{k}_intersection"] = inter; row[f"top{k}_union"] = union
                    row[f"top{k}_jaccard"] = round(inter / union, 6) if union else 1.0
                writer.writerow(row)
    with (out / "latency_metrics.csv").open("w", newline="", encoding="utf-8") as f:
        fields = ["method", "case_id", "status", "candidate_fetch_depth", "total_latency_ms", "query_calls", "unique_sections", "top20_complete"]
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(latency_rows)

    current_protected = {str(p.relative_to(ROOT)): sha(p) for p in protected_files}
    if current_protected != protected_hashes:
        raise RuntimeError("Protected prior run, E1, manifest, or v2 packet changed")
    timestamp = datetime.now(timezone.utc).isoformat()
    output_files = [p for p in out.iterdir() if p.is_file() and p.name != "experiment_manifest.json"]
    output_hashes = {p.name: sha(p) for p in output_files}
    manifest = {"status": "EXPLORATORY_STEP4C_SECTION_TOP20", "run_id": run_id,
        "timestamp_utc": timestamp, "snapshot_database": str(SNAPSHOT_DB), "snapshot_collection": COLLECTION_NAME,
        "snapshot_sha256": SNAPSHOT_SHA, "snapshot_records": 536, "snapshot_sections": 358,
        "model": MODEL, "model_digest": DIGEST, "embedding_dimension": DIMENSION,
        "packet_sha256": packet_hashes, "query_cases": 8,
        "candidate_depth_policy": list(DEPTHS), "candidate_depths_executed": used_depths,
        "selected_final_depth": deepest, "e1_rerun": False, "e1_reused_existing": True,
        "completion_counts": {"E1": sum(r.get("top20_complete") for r in all_method_rows["E1"]),
            **{m: sum(r.get("top20_complete") for r in final_rows_by_method[m]) for m in ("E2", "E3", "E4")}},
        "final_unique_section_counts": {"E1": {r["case_id"]: len(r["section_rankings"]) for r in all_method_rows["E1"]},
            **{m: {r["case_id"]: r.get("unique_sections", len(r.get("section_rankings", []))) for r in final_rows_by_method[m]} for m in ("E2", "E3", "E4")}},
        "failures": [{"method": m, "case_id": r["case_id"], "candidate_depth": r.get("candidate_fetch_depth"),
                      "failure_phase": r.get("failure_phase"), "error_type": r.get("error_type"),
                      "error": r.get("error"), "traceback": r.get("traceback")}
                     for m, rows in final_rows_by_method.items() for r in rows if r.get("status") == "failed"],
        "protected_file_sha256_before_after": protected_hashes, "external_llm_calls": 0,
        "gold_labels_used": False, "relevance_metrics": "N/A_NO_ADJUDICATED_GOLD",
        "official_benchmark_status": "BLOCKED", "output_sha256": output_hashes}
    (out / "experiment_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    ACTIVE_CONTEXT.update({"method": "all", "case_id": "all_cases", "candidate_depth": deepest,
                           "phase": "summary_generation"})
    summary = ["# Step 4C Section-Level Top-20 Summary", "", "Exploratory only. No adjudicated labels were available; relevance metrics are N/A. Official benchmark status remains BLOCKED.", "",
        f"Snapshot: 536 records, 358 sections; SHA-256 `{SNAPSHOT_SHA}`. Model `{MODEL}`, digest `{DIGEST}`, dimension 768.",
        f"Candidate depths executed uniformly: {', '.join(map(str, used_depths))}. E1 was reused and not rerun.", "",
        "| Case | E1 | E2 | E3 | E4 |", "|---|---:|---:|---:|---:|"]
    for case in cases:
        cid = case["case_id"]
        counts = section_counts_by_method((r for r in section_rows), cid, ("E1", "E2", "E3", "E4"))
        summary.append(f"| {cid} | " + " | ".join(map(str, counts)) + " |")
    summary += ["", f"Completion counts (20 unique section IDs): {json.dumps(manifest['completion_counts'])}.", "No model outputs were treated as labels; no accuracy or retrieval relevance metric was calculated.", ""]
    (out / "run_summary.md").write_text("\n".join(summary), encoding="utf-8")
    print(json.dumps({"run_dir": str(out), "selected_final_depth": deepest,
        "completion_counts": manifest["completion_counts"], "manifest": str(out / "experiment_manifest.json")}, indent=2))
    return 0 if not manifest["failures"] and all(v == 8 for v in manifest["completion_counts"].values()) else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        full_traceback = traceback.format_exc()
        failure = {"status": "BLOCKED_OR_FAILED", "error_type": type(exc).__name__,
                   "error": str(exc), "context": ACTIVE_CONTEXT,
                   "traceback": full_traceback}
        if ACTIVE_RUN_DIR is not None:
            (ACTIVE_RUN_DIR / "failure_traceback.txt").write_text(full_traceback, encoding="utf-8")
            (ACTIVE_RUN_DIR / "failure_context.json").write_text(json.dumps(failure, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(failure, indent=2), file=sys.stderr)
        raise SystemExit(2)
