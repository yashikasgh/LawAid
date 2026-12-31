"""Run the Step 4 local exploratory retrieval comparison on an isolated copy.

This command never computes legal accuracy metrics. It reads the existing
research collection through Chroma get() calls, exports its stored embeddings,
and writes a separate collection and protected local result bundle.
"""
from __future__ import annotations

import csv
import hashlib
import json
import platform
import re
import statistics
import sys
import time
from unittest.mock import patch
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

import chromadb
import ollama

ROOT = Path(__file__).resolve().parents[3]
SOURCE_DB = ROOT / "evaluation/data/chroma_lawaid_research_nomic_v1"
SOURCE_COLLECTION = "lawaid_research_nomic_v1"
TARGET_DB = ROOT / "evaluation/data/chroma_lawaid_step4_exploratory_v1"
TARGET_COLLECTION = "lawaid_step4_exploratory_v1"
OUT = ROOT / "evaluation/results/lawaid_e1_e4_exploratory"
PACKET_PATHS = [
    ROOT / "evaluation/datasets/pilot_annotation/annotator_1_v2.jsonl",
    ROOT / "evaluation/datasets/pilot_annotation/annotator_2_v2.jsonl",
]
EXPECTED_PACKET_SHA256 = "d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a"
EXPECTED_IDS = ["PILOT-001", "PILOT-002", "PILOT-003", "PILOT-004",
                "PILOT-006", "PILOT-008", "PILOT-010", "PILOT-011"]
MODEL = "nomic-embed-text:latest"
EXPECTED_DIMENSION = 768


def _sha_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _sha_file(path: Path) -> str:
    return _sha_bytes(path.read_bytes())


def _jsonable(value: Any) -> Any:
    if hasattr(value, "tolist"):
        return _jsonable(value.tolist())
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if hasattr(value, "item"):
        return value.item()
    return value


def _records(collection: Any) -> list[dict[str, Any]]:
    data = collection.get(include=["documents", "metadatas", "embeddings"])
    rows = []
    for doc_id, document, metadata, embedding in zip(
        data.get("ids", []), data.get("documents", []),
        data.get("metadatas", []), data.get("embeddings", []),
    ):
        rows.append({"id": str(doc_id), "document": document or "",
                     "metadata": metadata or {},
                     "embedding": [float(x) for x in embedding]})
    return sorted(rows, key=lambda row: row["id"])


def _records_digest(rows: list[dict[str, Any]]) -> str:
    digest = hashlib.sha256()
    for row in rows:
        digest.update(json.dumps(row, sort_keys=True, ensure_ascii=False,
                                 separators=(",", ":")).encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


def export_isolated_copy(source_db: Path = SOURCE_DB, target_db: Path = TARGET_DB,
                         out_dir: Path = OUT) -> dict[str, Any]:
    """Read/export source and copy it into a new database without source writes."""
    from ai.rag.retrieval.retrieve_bns import DB_PATH as PRODUCTION_DB
    if source_db.resolve() == Path(PRODUCTION_DB).resolve():
        raise ValueError("Exploratory source must not be production ChromaDB")
    if target_db.resolve() in {source_db.resolve(), Path(PRODUCTION_DB).resolve()}:
        raise ValueError("Exploratory target must be a different isolated path")
    if target_db.exists() and any(target_db.iterdir()):
        raise FileExistsError(f"Refusing to overwrite nonempty exploratory target {target_db}")
    out_dir.mkdir(parents=True, exist_ok=True)
    snapshot_path = out_dir / "corpus_snapshot_records.jsonl"
    if snapshot_path.exists():
        raise FileExistsError(f"Refusing to overwrite snapshot {snapshot_path}")

    source_client = chromadb.PersistentClient(path=str(source_db))
    source = source_client.get_collection(SOURCE_COLLECTION, embedding_function=None)
    count_before = source.count()
    source_metadata = _jsonable(source.metadata or {})
    source_configuration = _jsonable(getattr(source, "configuration", {}))
    source_rows_before = _records(source)
    source_digest_before = _records_digest(source_rows_before)
    if count_before != len(source_rows_before):
        raise RuntimeError("Source count and exported record count differ")
    if len({row["id"] for row in source_rows_before}) != count_before:
        raise RuntimeError("Source has duplicate document IDs")
    dimensions = sorted({len(row["embedding"]) for row in source_rows_before})
    if dimensions != [EXPECTED_DIMENSION]:
        raise RuntimeError(f"Stored vector dimensions {dimensions} do not match expected 768")
    sections = {str(row["metadata"].get("section", "")) for row in source_rows_before}
    if "" in sections:
        sections.remove("")
    if count_before != 536 or len(sections) != 358:
        raise RuntimeError(f"Source collection parity mismatch: {count_before} records / {len(sections)} sections")

    with snapshot_path.open("x", encoding="utf-8", newline="\n") as handle:
        for row in source_rows_before:
            handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n")
    snapshot_file_sha = _sha_file(snapshot_path)

    target_client = chromadb.PersistentClient(path=str(target_db))
    if any((item.name if hasattr(item, "name") else str(item)) == TARGET_COLLECTION
           for item in target_client.list_collections()):
        raise FileExistsError(f"Refusing to overwrite existing collection {TARGET_COLLECTION}")
    target_metadata = dict(source_metadata)
    target_metadata.update({"step4_snapshot_source_collection": SOURCE_COLLECTION,
                            "step4_snapshot_records_sha256": source_digest_before,
                            "step4_snapshot_created_utc": datetime.now(timezone.utc).isoformat()})
    target = target_client.create_collection(
        name=TARGET_COLLECTION, metadata=target_metadata,
        configuration=source_configuration or None, embedding_function=None,
    )
    batch_size = 64
    for start in range(0, len(source_rows_before), batch_size):
        batch = source_rows_before[start:start + batch_size]
        target.add(ids=[row["id"] for row in batch],
                   documents=[row["document"] for row in batch],
                   metadatas=[row["metadata"] for row in batch],
                   embeddings=[row["embedding"] for row in batch])
    target_rows = _records(target)
    target_digest = _records_digest(target_rows)
    if target.count() != count_before or target_digest != source_digest_before:
        raise RuntimeError("Isolated copy failed record/vector/metadata digest validation")

    # Re-read original after export/copy. This checks logical contents and count;
    # all source operations above are get()/count() only.
    source_rows_after = _records(source)
    count_after = source.count()
    source_digest_after = _records_digest(source_rows_after)
    if count_after != count_before or source_digest_after != source_digest_before:
        raise RuntimeError("Original research collection changed during snapshot export")

    # Counts of enrichment indicators are diagnostic text searches, not section labels.
    enrichment_counts = {
        "documents_containing_schedule_i_phrase": sum(bool(re.search(r"\bschedule\s+i\b", r["document"], re.I)) for r in source_rows_before),
        "documents_containing_punishment_word": sum(bool(re.search(r"\bpunishment\b", r["document"], re.I)) for r in source_rows_before),
        "documents_containing_penalty_word": sum(bool(re.search(r"\bpenalty\b", r["document"], re.I)) for r in source_rows_before),
        "metadata_has_bailable_key": sum("bailable" in r["metadata"] for r in source_rows_before),
        "metadata_has_cognizable_key": sum("cognizable" in r["metadata"] for r in source_rows_before),
        "metadata_has_punishment_key": sum("punishment" in r["metadata"] for r in source_rows_before),
        "metadata_has_penalty_key": sum("penalty" in r["metadata"] for r in source_rows_before),
    }
    return {
        "status": "isolated_copy_verified", "source_db": str(source_db),
        "source_collection": SOURCE_COLLECTION, "target_db": str(target_db),
        "target_collection": TARGET_COLLECTION, "source_count_before": count_before,
        "source_count_after_copy": count_after, "target_count": target.count(),
        "unique_sections": len(sections), "vector_dimensions": dimensions,
        "source_record_content_sha256_before": source_digest_before,
        "source_record_content_sha256_after": source_digest_after,
        "target_record_content_sha256": target_digest,
        "snapshot_file": str(snapshot_path), "snapshot_file_sha256": snapshot_file_sha,
        "source_collection_metadata": source_metadata,
        "source_collection_configuration": source_configuration,
        "target_collection_configuration": _jsonable(target.configuration),
        "enrichment_presence_counts": enrichment_counts,
        "source_collection_operations": ["count", "get"],
        "source_mutations_requested": False,
    }


def _load_cases() -> list[dict[str, Any]]:
    packets = []
    for path in PACKET_PATHS:
        if _sha_file(path) != EXPECTED_PACKET_SHA256:
            raise RuntimeError(f"Packet SHA-256 mismatch: {path.name}")
        packets.append([json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()])
    if packets[0] != packets[1] or [row["case_id"] for row in packets[0]] != EXPECTED_IDS:
        raise RuntimeError("The v2 packets do not match or do not contain the expected eight IDs")
    for row in packets[0]:
        if any(row.get(key) is not None for key in ("applicable_provisions", "uncertainty_notes", "insufficient_information", "alternative_interpretations")):
            raise RuntimeError("Packet annotation fields must be blank for exploratory use")
    return packets[0]


def _compact_item(item: dict[str, Any]) -> dict[str, Any]:
    return {key: _jsonable(value) for key, value in item.items()
            if key not in {"text", "target_clause_text", "clauses"}}


def _section_view(items: list[dict[str, Any]], limit: int = 20) -> list[dict[str, Any]]:
    found = set()
    result = []
    for item in items:
        section = str(item.get("section", "")).strip()
        if not section or section in found:
            continue
        found.add(section)
        result.append({"section_id": section, "title": item.get("title", ""),
                       "document_id": item.get("id", item.get("document_id", "")),
                       "rank": len(result) + 1, "source_rank": item.get("rank"),
                       "source": item.get("retrieval_method", "unknown"),
                       "score": item.get("score"), "distance": item.get("distance")})
        if len(result) >= limit:
            break
    return result


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def _method_failure_rows(method: str, error_code: str) -> list[dict[str, Any]]:
    return [{"case_id": case_id, "method": method,
             "status": "not_run_model_digest_verification_failed",
             "error_code": error_code, "raw_top20": [], "section_top20": [],
             "top20_complete": False,
             "legal_accuracy_metrics": "N/A_NO_ADJUDICATED_GOLD"}
            for case_id in EXPECTED_IDS]


def _check_model(model_digest: str) -> dict[str, Any]:
    client = ollama.Client(host="http://127.0.0.1:11434", timeout=5.0)
    try:
        response = client.list()
        available = [m for m in (getattr(response, "models", []) or [])
                     if getattr(m, "model", None) == MODEL]
        if not available:
            return {"status": "model_not_listed", "model": MODEL, "expected_digest": model_digest}
        current_digest = getattr(available[0], "digest", None)
        if current_digest != model_digest:
            return {"status": "digest_mismatch", "model": MODEL,
                    "expected_digest": model_digest, "observed_digest": current_digest}
        return {"status": "verified", "model": MODEL, "digest": current_digest}
    except Exception as exc:
        return {"status": "unavailable", "model": MODEL,
                "error_type": type(exc).__name__,
                "reason": "local Ollama model-list request timed out or failed"}


def run_exploratory(out_dir: Path = OUT, target_db: Path = TARGET_DB) -> dict[str, Any]:
    if out_dir.exists() and any(out_dir.iterdir()):
        raise FileExistsError(f"Refusing to overwrite nonempty result directory {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)
    cases = _load_cases()
    copy_report = export_isolated_copy(target_db=target_db, out_dir=out_dir)
    (out_dir / "corpus_snapshot_manifest.json").write_text(
        json.dumps(copy_report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    from ai.security.privacy_gateway import sanitize_text
    from evaluation.run_research_experiment import _bm25, _query_variants, _load_chroma_corpus

    snapshot_client = chromadb.PersistentClient(path=str(target_db))
    snapshot = snapshot_client.get_collection(TARGET_COLLECTION, embedding_function=None)
    corpus = _load_chroma_corpus(str(target_db), TARGET_COLLECTION)
    doc_metadata = {doc_id: metadata for doc_id, metadata, _ in corpus}
    config_paths = {"E1": ROOT / "evaluation/configs/e1_bm25.json",
                    "E2": ROOT / "evaluation/configs/e2_dense.json",
                    "E3": ROOT / "evaluation/configs/e3_multiquery_rrf.json",
                    "E4": ROOT / "evaluation/configs/e4_hybrid_rrf.json"}
    configs = {method: json.loads(path.read_text(encoding="utf-8-sig")) for method, path in config_paths.items()}
    for config in configs.values():
        config["chroma_db_path"] = str(target_db)
        config["chroma_collection"] = TARGET_COLLECTION
    (out_dir / "experiment_configuration.json").write_text(json.dumps({
        "status": "EXPLORATORY_SNAPSHOT_CONFIGS", "source_config_sha256": {
            method: _sha_file(path) for method, path in config_paths.items()},
        "effective_configurations": configs,
        "official_benchmark_gate_status": "BLOCKED",
        "gold_labels_available": False,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    query_variant_rows = []
    clean_by_id = {}
    variants_by_id = {}
    for case in cases:
        cleaned = sanitize_text(case["complaint_narrative"]).get("sanitized_text", "")
        clean_by_id[case["case_id"]] = cleaned
        variants = _query_variants(cleaned, 2, True)
        variants_by_id[case["case_id"]] = variants
        query_variant_rows.append({"case_id": case["case_id"], "packet_version": "v2",
            "packet_sha256": EXPECTED_PACKET_SHA256,
            "variants": [{"variant_index": i + 1,
                          "variant_type": "original_sanitized_complaint" if i == 0 else "deterministic_offence_lexicon",
                          "query": variant} for i, variant in enumerate(variants)],
            "external_llm_used": False})
    _write_jsonl(out_dir / "query_variants.jsonl", query_variant_rows)

    e1_rows = []
    e1_latencies = []
    for case in cases:
        start = time.perf_counter()
        items = _bm25(clean_by_id[case["case_id"]], corpus, 20)
        elapsed = (time.perf_counter() - start) * 1000
        e1_latencies.append(elapsed)
        expanded = []
        for item in items:
            row = dict(item)
            row["metadata"] = doc_metadata.get(str(item.get("id", "")), {})
            expanded.append(row)
        e1_rows.append({"case_id": case["case_id"], "status": "completed",
            "query_sha256": _sha_bytes(clean_by_id[case["case_id"]].encode("utf-8")),
            "total_method_ms": round(elapsed, 3),
            "raw_top20": expanded,
            "section_top20": [{"section_id": str(item["section"]), "title": item.get("title", ""),
                               "document_id": item.get("id", ""), "rank": item.get("rank"),
                               "bm25_score": item.get("score")} for item in items],
            "top20_complete": len(items) == 20,
            "legal_accuracy_metrics": "N/A_NO_ADJUDICATED_GOLD"})
    _write_jsonl(out_dir / "e1_bm25_rankings.jsonl", e1_rows)

    stored_model_digest = str((snapshot.metadata or {}).get("embedding_model_digest", ""))
    model_check = _check_model(stored_model_digest)
    if model_check["status"] == "verified":
        # Dense and hybrid execution is allowed only after exact model digest parity.
        # This runner deliberately uses the production research retrieval path in
        # strict Ollama mode; it never enables Chroma's default embedding fallback.
        from ai.rag.retrieval import retrieve_bns
        from evaluation.research_retrieval import retrieve_research
        from ai.rag.retrieval.reranker import rerank_section_candidates
        dense_results: dict[str, list[dict[str, Any]]] = {"E2": [], "E3": [], "E4": []}
        dense_latency: dict[str, list[float]] = {"E2": [], "E3": [], "E4": []}
        for method, retrieval_mode in (("E2", "dense"), ("E3", "dense"), ("E4", "hybrid")):
            for case in cases:
                variants = [clean_by_id[case["case_id"]]] if method in {"E2", "E4"} else variants_by_id[case["case_id"]]
                all_items = []
                per_query = []
                started = time.perf_counter()
                try:
                    for variant_index, query in enumerate(variants, 1):
                        embed_times = []
                        original_embed = retrieve_bns.OLLAMA_EMBED_CLIENT.embed
                        def timed_embed(*args: Any, **kwargs: Any) -> Any:
                            embed_started = time.perf_counter()
                            try:
                                return original_embed(*args, **kwargs)
                            finally:
                                embed_times.append((time.perf_counter() - embed_started) * 1000)
                        with patch.object(retrieve_bns.OLLAMA_EMBED_CLIENT, "embed", side_effect=timed_embed):
                            rows = retrieve_research(query, top_k=20, retrieval_mode=retrieval_mode,
                                db_path=target_db, collection_name=TARGET_COLLECTION,
                                embedding_model=MODEL, expected_dimension=EXPECTED_DIMENSION,
                                ollama_client=ollama.Client(host="http://127.0.0.1:11434", timeout=5.0))
                        diag = retrieve_bns.get_last_retrieval_diagnostics()
                        for rank, item in enumerate(rows, 1):
                            all_items.append({**item, "query": f"variant-{variant_index}",
                                              "rank": int(item.get("rank", rank))})
                        per_query.append({"variant_index": variant_index, "retrieved_count": len(rows),
                                          "vector_status": diag.get("vector_status"),
                                          "query_embedding_dimension": diag.get("query_embedding_dimension"),
                                          "query_embedding_ms": round(sum(embed_times), 3) if embed_times else "N/A",
                                          "retrieval_diagnostics": diag})
                    fusion_ms = 0.0
                    final_items = all_items
                    if method in {"E3", "E4"}:
                        fuse_start = time.perf_counter()
                        fused = rerank_section_candidates(all_items, top_k=20, rrf_k=60)
                        # The reranker adds 0.1 * best_similarity. Config preserves
                        # or cancels that component according to the configured weight.
                        weight = float(configs[method]["similarity_bonus_weight"])
                        for row in fused:
                            best = float(row.get("best_similarity", 0.0))
                            row["rrf_component"] = round(float(row.get("section_rrf_score", 0.0)) - .1 * best, 8)
                            row["similarity_bonus_component"] = round(weight * best, 8)
                            row["section_rrf_score"] = round(row["rrf_component"] + row["similarity_bonus_component"], 6)
                        fused.sort(key=lambda row: row.get("section_rrf_score", 0), reverse=True)
                        final_items = fused
                        fusion_ms = (time.perf_counter() - fuse_start) * 1000
                    elapsed = (time.perf_counter() - started) * 1000
                    dense_latency[method].append(elapsed)
                    raw_top = [_compact_item(item) for item in all_items[:20]]
                    section_top = (_section_view(final_items, 20) if method == "E2"
                                   else [{"section_id": str(row.get("section", "")),
                                          "title": row.get("title", ""), "rank": idx + 1,
                                          "section_rrf_score": row.get("section_rrf_score"),
                                          "rrf_component": row.get("rrf_component"),
                                          "similarity_bonus_component": row.get("similarity_bonus_component"),
                                          "query_occurrences": row.get("query_occurrences"),
                                          "candidate_sources": sorted({str(c.get("retrieval_method", "unknown")) for c in row.get("clauses", [])})}
                                         for idx, row in enumerate(final_items[:20])])
                    dense_results[method].append({"case_id": case["case_id"], "status": "completed",
                        "raw_top20": raw_top, "section_top20": section_top,
                        "pre_fusion_candidate_count": len(all_items), "per_query": per_query,
                        "total_method_ms": round(elapsed, 3),
                        "query_embedding_ms": round(sum(q["query_embedding_ms"] for q in per_query
                            if isinstance(q.get("query_embedding_ms"), (int, float))), 3),
                        "underlying_retrieval_calls": len(variants), "fusion_ms": round(fusion_ms, 3),
                        "top20_complete": len(section_top) == 20,
                        "legal_accuracy_metrics": "N/A_NO_ADJUDICATED_GOLD"})
                except Exception as exc:
                    dense_results[method].append({"case_id": case["case_id"], "status": "failed",
                        "error_type": type(exc).__name__, "raw_top20": [], "section_top20": [],
                        "underlying_retrieval_calls": len(per_query),
                        "legal_accuracy_metrics": "N/A_NO_ADJUDICATED_GOLD"})
                    # Do not repeatedly hit an unavailable local service.
                    model_check = {"status": "runtime_failure", "model": MODEL,
                                   "error_type": type(exc).__name__,
                                   "reason": "strict local retrieval failed; fallback remained disabled"}
                    break
            if model_check["status"] != "verified":
                break
        for method in ("E2", "E3", "E4"):
            if model_check["status"] == "verified" and len(dense_results[method]) == len(cases):
                pass
            else:
                existing = {row["case_id"] for row in dense_results[method]}
                for case in cases:
                    if case["case_id"] not in existing:
                        dense_results[method].append({"case_id": case["case_id"], "status": "not_attempted_after_strict_failure",
                            "error_type": model_check.get("error_type", model_check.get("status")),
                            "raw_top20": [], "section_top20": [], "underlying_retrieval_calls": 0,
                            "legal_accuracy_metrics": "N/A_NO_ADJUDICATED_GOLD"})
            dense_results[method].sort(key=lambda row: EXPECTED_IDS.index(row["case_id"]))
            _write_jsonl(out_dir / {"E2": "e2_dense_rankings.jsonl", "E3": "e3_multiquery_rrf_rankings.jsonl",
                                    "E4": "e4_hybrid_rrf_rankings.jsonl"}[method], dense_results[method])
    else:
        error_code = "ollama_unavailable" if model_check["status"] == "unavailable" else "model_digest_not_verified"
        for method, filename in (("E2", "e2_dense_rankings.jsonl"),
                                 ("E3", "e3_multiquery_rrf_rankings.jsonl"),
                                 ("E4", "e4_hybrid_rrf_rankings.jsonl")):
            _write_jsonl(out_dir / filename, _method_failure_rows(method, error_code))

    by_method = {"E1": e1_rows}
    for method, filename in (("E2", "e2_dense_rankings.jsonl"), ("E3", "e3_multiquery_rrf_rankings.jsonl"),
                             ("E4", "e4_hybrid_rrf_rankings.jsonl")):
        by_method[method] = [json.loads(line) for line in (out_dir / filename).read_text(encoding="utf-8").splitlines() if line.strip()]
    comparison_rows = []
    methods = ("E1", "E2", "E3", "E4")
    for case_id in EXPECTED_IDS:
        case_methods = {method: next(row for row in by_method[method] if row["case_id"] == case_id)
                        for method in methods}
        for i, method_a in enumerate(methods):
            for method_b in methods[i + 1:]:
                a, b = case_methods[method_a], case_methods[method_b]
                ra, rb = a.get("section_top20", []), b.get("section_top20", [])
                top5_a = [x.get("section_id", "") for x in ra[:5]]
                top5_b = [x.get("section_id", "") for x in rb[:5]]
                top10_a = [x.get("section_id", "") for x in ra[:10]]
                top10_b = [x.get("section_id", "") for x in rb[:10]]
                def overlap(left: list[str], right: list[str]) -> tuple[int | str, int | str, float | str]:
                    if a.get("status") != "completed" or b.get("status") != "completed":
                        return "N/A", "N/A", "N/A"
                    shared, union = len(set(left) & set(right)), len(set(left) | set(right))
                    return shared, union, (shared / union if union else 1.0)
                common5, union5, j5 = overlap(top5_a, top5_b)
                common10, union10, j10 = overlap(top10_a, top10_b)
                comparison_rows.append({"case_id": case_id, "method_a": method_a, "method_b": method_b,
                    "method_a_status": a.get("status"), "method_b_status": b.get("status"),
                    "top5_a": json.dumps(top5_a), "top5_b": json.dumps(top5_b),
                    "top5_intersection": common5, "top5_union": union5, "top5_jaccard": j5,
                    "top10_intersection": common10, "top10_union": union10, "top10_jaccard": j10})
    with (out_dir / "ranking_comparison.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(comparison_rows[0]))
        writer.writeheader(); writer.writerows(comparison_rows)

    latency_rows = []
    for method in methods:
        rows = by_method[method]
        completed = [row for row in rows if row.get("status") == "completed"]
        for row in rows:
            latency_rows.append({"method": method, "case_id": row["case_id"],
                "status": row.get("status"), "total_method_ms": row.get("total_method_ms", "N/A"),
                "query_embedding_ms": row.get("query_embedding_ms", "N/A_NOT_APPLICABLE" if method == "E1" else "N/A_NOT_INSTRUMENTED"),
                "fusion_ms": row.get("fusion_ms", "N/A"),
                "underlying_retrieval_calls": row.get("underlying_retrieval_calls", 1 if method == "E1" and row.get("status") == "completed" else 0),
                "top20_count": len(row.get("section_top20", [])), "cold_start_ms": "N/A_NOT_ISOLATED"})
        times = [row.get("total_method_ms") for row in completed if isinstance(row.get("total_method_ms"), (int, float))]
        latency_rows.append({"method": method, "case_id": "AGGREGATE_MEAN_MEDIAN",
            "status": "descriptive_single_pass_only" if times else "N/A",
            "total_method_ms": f"mean={statistics.mean(times):.3f};median={statistics.median(times):.3f}" if times else "N/A",
            "query_embedding_ms": "N/A_NOT_INSTRUMENTED", "fusion_ms": "N/A",
            "underlying_retrieval_calls": "N/A", "top20_count": "N/A", "cold_start_ms": "N/A_NOT_ISOLATED"})
    with (out_dir / "latency_metrics.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(latency_rows[0])); writer.writeheader(); writer.writerows(latency_rows)

    copy_report["model_runtime_check"] = model_check
    copy_report["packet_sha256"] = EXPECTED_PACKET_SHA256
    copy_report["query_case_count"] = len(cases)
    copy_report["experiment_type"] = "EXPLORATORY"
    copy_report["corpus_approval"] = "NOT_APPROVED"
    copy_report["gold_labels_available"] = False
    copy_report["benchmark_valid"] = False
    copy_report["legal_accuracy_metrics"] = "NOT_COMPUTED"
    copy_report["query_counts"] = {m: sum(r.get("status") == "completed" for r in by_method[m]) for m in methods}
    copy_report["top20_completion_counts"] = {m: sum(r.get("top20_complete") is True for r in by_method[m]) for m in methods}
    copy_report["unique_returned_sections"] = {m: sorted({str(item.get("section_id")) for row in by_method[m]
        for item in row.get("section_top20", [])}) for m in methods}
    copy_report["rank_overlap_method"] = "Jaccard of unique section-ID sets in each method's top 5/top 10; only computed when both methods completed; no relevance inference."
    copy_report["environment"] = {"python": sys.version, "platform": platform.platform(),
        "processor": platform.processor(), "chromadb_version": chromadb.__version__,
        "ollama_python_package_version": _package_version("ollama"),
        "model_startup_time": "N/A_NOT_ISOLATED", "cold_warm_state": "not controlled"}
    source_after = chromadb.PersistentClient(path=str(SOURCE_DB)).get_collection(
        SOURCE_COLLECTION, embedding_function=None)
    copy_report["source_collection_after_experiments_count"] = source_after.count()
    copy_report["source_collection_after_experiments_sha256"] = _records_digest(_records(source_after))
    copy_report["original_collection_unchanged"] = (
        copy_report["source_collection_after_experiments_count"] == copy_report["source_count_before"]
        and copy_report["source_collection_after_experiments_sha256"] == copy_report["source_record_content_sha256_before"])

    _write_diagnostics(out_dir, copy_report, by_method, query_variant_rows)
    (out_dir / "run_log.md").write_text(
        "# Step 4 exploratory run log\n\n"
        f"Run UTC: `{datetime.now(timezone.utc).isoformat()}`\n\n"
        f"The source collection was read using count/get only and copied into `{target_db}`. "
        f"Source content digest before/after: `{copy_report['source_record_content_sha256_before']}` / "
        f"`{copy_report['source_record_content_sha256_after']}`.\n\n"
        f"Packet: v2 SHA-256 `{EXPECTED_PACKET_SHA256}`; 8 matching neutral narratives. "
        "No gold labels, source mappings, AI preliminary annotations, or external calls were used.\n\n"
        f"Ollama local model-list verification: `{model_check['status']}`. "
        "Dense-dependent runs stop on missing or mismatched digest; no fallback is permitted.\n\n"
        "This run contains exploratory ranking/latency diagnostics only. Legal accuracy metrics were not computed.\n",
        encoding="utf-8")
    artifact_hashes = {path.name: _sha_file(path) for path in out_dir.iterdir()
                       if path.is_file() and path.name != "exploratory_experiment_manifest.json"}
    manifest = {**copy_report, "artifact_sha256": artifact_hashes,
                "manifest_note": "Exploratory engineering diagnostics only; no legal accuracy or benchmark metrics."}
    (out_dir / "exploratory_experiment_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def _package_version(name: str) -> str:
    try:
        return version(name)
    except PackageNotFoundError:
        return "unavailable"


def _write_diagnostics(out_dir: Path, manifest: dict[str, Any], by_method: dict[str, list[dict[str, Any]]],
                       query_variants: list[dict[str, Any]]) -> None:
    statuses = {method: {str(row.get("status")) for row in rows} for method, rows in by_method.items()}
    lines = ["# Exploratory retrieval diagnostics", "",
        "This is an engineering smoke comparison, not a legal benchmark. All legal accuracy metrics are `N/A_NO_ADJUDICATED_GOLD`.", "",
        f"- Snapshot: {manifest['target_collection']} ({manifest['target_count']} records; {manifest['unique_sections']} section IDs).",
        f"- Snapshot record-content SHA-256: `{manifest['target_record_content_sha256']}`.",
        f"- Original collection unchanged by count/content hash: `{manifest.get('original_collection_unchanged')}`.",
        f"- Local model check: `{manifest['model_runtime_check']['status']}`; no model fallback is allowed.",
        f"- E1–E4 completion statuses: `{json.dumps({k: sorted(v) for k, v in statuses.items()})}`.", "",
        "## Corpus content audit", "",
        f"The exported documents contain the phrase Schedule I in {manifest['enrichment_presence_counts']['documents_containing_schedule_i_phrase']} of {manifest['source_count_before']} records; the word ‘punishment’ in {manifest['enrichment_presence_counts']['documents_containing_punishment_word']} and ‘penalty’ in {manifest['enrichment_presence_counts']['documents_containing_penalty_word']}. Metadata contains `bailable` and `cognizable` keys on {manifest['enrichment_presence_counts']['metadata_has_bailable_key']} and {manifest['enrichment_presence_counts']['metadata_has_cognizable_key']} records. Text/metadata provenance for derived summaries remains unverified.", "",
        "## Ranking and timing", "",
        "Only completed E1 rows can be described. E2/E3/E4 rankings and overlaps are N/A when the exact local model digest cannot be verified. No provision is called correct, relevant, applicable, or a winner. Latencies are single-pass local observations; cold-start was not isolated.", "",
        f"E3 deterministic query variants were prepared for {len(query_variants)} cases; these are lexical rule-based expansions, not labels. Their exact query strings are in the access-restricted `query_variants.jsonl`.", "",
        "## Failure and gate", "",
        "E2/E3/E4 stop before dense retrieval if local Ollama model-list verification fails or the digest differs. E4 does not fall back to keyword-only output under strict research mode. The official benchmark gate remains BLOCKED.", ""]
    (out_dir / "retrieval_diagnostics.md").write_text("\n".join(lines), encoding="utf-8")
    summary = ["# Exploratory E1–E4 results summary", "",
        "**Classification: exploratory engineering diagnostics only.** `corpus_approval=NOT_APPROVED`; `gold_labels_available=false`; `benchmark_valid=false`; `legal_accuracy_metrics=NOT_COMPUTED`.", "",
        f"Source collection copy: {manifest['source_count_before']} records / {manifest['unique_sections']} unique section IDs. Target copy count: {manifest['target_count']}. Source logical content hash matched before/after: {manifest['original_collection_unchanged']}.", "",
        "Query and top-20 completion counts:", "",
        "| Method | Successful query cases | Top-20 completed | Status |", "|---|---:|---:|---|"]
    for method in ("E1", "E2", "E3", "E4"):
        completed = [row for row in by_method[method] if row.get("status") == "completed"]
        top20 = sum(row.get("top20_complete") is True for row in by_method[method])
        summary.append(f"| {method} | {len(completed)}/8 | {top20}/8 | {', '.join(sorted({str(row.get('status')) for row in by_method[method]}))} |")
    summary += ["", f"Model verification status: `{manifest['model_runtime_check']['status']}`. No official benchmark metrics were computed. The exact snapshot, run failures, latency and ranking comparison are in adjacent artifacts.", ""]
    (out_dir / "exploratory_results_summary.md").write_text("\n".join(summary), encoding="utf-8")


def main() -> int:
    manifest = run_exploratory()
    print(json.dumps({"status": "exploratory_run_complete" if manifest.get("original_collection_unchanged") else "exploratory_run_partially_complete",
                      "copy_status": manifest["status"], "query_counts": manifest["query_counts"],
                      "top20_completion_counts": manifest["top20_completion_counts"],
                      "model_runtime_check": manifest["model_runtime_check"]["status"],
                      "benchmark_valid": False,
                      "manifest": str(OUT / "exploratory_experiment_manifest.json")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
