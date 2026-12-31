"""Resume only E2-E4 against the already isolated Step 4 snapshot.

This orchestration calls the existing LawAid retrieval and fusion functions.
It never rebuilds a collection, reads gold labels, or writes the E1 artifacts.
"""
from __future__ import annotations

import csv
import hashlib
import json
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import chromadb
import ollama

ROOT = Path(__file__).resolve().parents[3]
SNAPSHOT_DB = ROOT / "evaluation/data/chroma_lawaid_step4_exploratory_v1"
SNAPSHOT_COLLECTION = "lawaid_step4_exploratory_v1"
RESULTS = ROOT / "evaluation/results/lawaid_e1_e4_exploratory"
BASE_MANIFEST = RESULTS / "exploratory_experiment_manifest.json"
PACKETS = [ROOT / "evaluation/datasets/pilot_annotation/annotator_1_v2.jsonl",
           ROOT / "evaluation/datasets/pilot_annotation/annotator_2_v2.jsonl"]
EXPECTED_PACKET_SHA256 = "d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a"
EXPECTED_MODEL = "nomic-embed-text:latest"
EXPECTED_DIGEST = "0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f"
EXPECTED_DIM = 768
EXPECTED_SNAPSHOT_DIGEST = "eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e"
METHODS = ("E2", "E3", "E4")
CONFIG_FILES = {"E2": "e2_dense.json", "E3": "e3_multiquery_rrf.json", "E4": "e4_hybrid_rrf.json"}
OUTPUT_FILES = {"E2": "e2_dense_rankings.jsonl", "E3": "e3_multiquery_rrf_rankings.jsonl", "E4": "e4_hybrid_rrf_rankings.jsonl"}


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record_digest(rows: list[dict[str, Any]]) -> str:
    h = hashlib.sha256()
    for row in sorted(rows, key=lambda x: str(x["id"])):
        h.update(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()


def jsonable(value: Any) -> Any:
    return value.tolist() if hasattr(value, "tolist") else value


def verify_snapshot() -> tuple[Any, str]:
    base = json.loads(BASE_MANIFEST.read_text(encoding="utf-8"))
    if base.get("target_record_content_sha256") != EXPECTED_SNAPSHOT_DIGEST:
        raise RuntimeError("Existing manifest does not pin the expected isolated snapshot")
    if base.get("target_db") != str(SNAPSHOT_DB):
        if Path(base.get("target_db", "")).resolve() != SNAPSHOT_DB.resolve():
            raise RuntimeError("Manifest snapshot path differs from the approved isolated snapshot")
    client = chromadb.PersistentClient(path=str(SNAPSHOT_DB))
    collection = client.get_collection(SNAPSHOT_COLLECTION, embedding_function=None)
    data = collection.get(include=["documents", "metadatas", "embeddings"])
    rows = []
    for i, item_id in enumerate(data["ids"]):
        rows.append({"id": str(item_id), "document": data["documents"][i] or "",
                     "metadata": data["metadatas"][i] or "",
                     "embedding": [float(v) for v in data["embeddings"][i]]})
    dims = {len(r["embedding"]) for r in rows}
    sections = {str(r["metadata"].get("section", "")).strip() for r in rows}
    sections.discard("")
    digest = record_digest(rows)
    if len(rows) != 536 or len({r["id"] for r in rows}) != 536 or len(sections) != 358 or dims != {EXPECTED_DIM}:
        raise RuntimeError(f"Snapshot parity failed: records={len(rows)}, sections={len(sections)}, dimensions={sorted(dims)}")
    if digest != EXPECTED_SNAPSHOT_DIGEST:
        raise RuntimeError(f"Snapshot content digest mismatch: {digest}")
    meta = collection.metadata or {}
    if meta.get("embedding_model_identifier") != EXPECTED_MODEL or meta.get("embedding_model_digest") != EXPECTED_DIGEST:
        raise RuntimeError("Snapshot model identifier/digest differs from required model")
    if int(meta.get("embedding_dimension", -1)) != EXPECTED_DIM:
        raise RuntimeError("Snapshot metadata dimension differs from 768")
    return collection, digest


def load_packets() -> tuple[list[dict[str, Any]], dict[str, str]]:
    hashes = {p.name: sha_file(p) for p in PACKETS}
    if any(value != EXPECTED_PACKET_SHA256 for value in hashes.values()):
        raise RuntimeError("A v2 packet hash does not match the pinned packet")
    packets = [[json.loads(line) for line in p.read_text(encoding="utf-8-sig").splitlines() if line.strip()] for p in PACKETS]
    if packets[0] != packets[1] or len(packets[0]) != 8:
        raise RuntimeError("Reviewer packets differ or do not contain exactly eight cases")
    for row in packets[0]:
        if any(row.get(key) is not None for key in (
            "applicable_provisions", "uncertainty_notes", "insufficient_information",
            "alternative_interpretations",
        )):
            raise RuntimeError("Gold-label fields must be blank")
    return packets[0], hashes


def compact(item: dict[str, Any]) -> dict[str, Any]:
    return {k: jsonable(v) for k, v in item.items() if k not in {"text", "target_clause_text", "clauses"}}


def main() -> int:
    run_id = datetime.now(timezone.utc).strftime("step4b_%Y%m%dT%H%M%S%fZ")
    run_dir = RESULTS / run_id
    if run_dir.exists():
        raise RuntimeError(f"Refusing to overwrite run directory: {run_dir}")

    # Capture prior outputs before doing work; they are checked unchanged at the end.
    protected = [RESULTS / "e1_bm25_rankings.jsonl", RESULTS / "latency_metrics.csv", BASE_MANIFEST]
    protected_hashes = {str(p.relative_to(ROOT)): sha_file(p) for p in protected}
    collection, snapshot_hash = verify_snapshot()
    cases, packet_hashes = load_packets()

    # Exact tag identity and a single small embedding are mandatory preconditions.
    local = ollama.Client(host="http://127.0.0.1:11434", timeout=20.0)
    listed = local.list()
    model = next((m for m in (getattr(listed, "models", []) or [])
                  if getattr(m, "model", None) == EXPECTED_MODEL), None)
    digest = getattr(model, "digest", None) if model else None
    if digest != EXPECTED_DIGEST:
        raise RuntimeError(f"Ollama digest mismatch or model absent: observed={digest!r}")
    embed_response = local.embed(model=EXPECTED_MODEL, input="Step 4B local embedding dimension check.")
    vectors = getattr(embed_response, "embeddings", None) or []
    if len(vectors) != 1 or len(vectors[0]) != EXPECTED_DIM:
        raise RuntimeError(f"Ollama embedding check failed: vector_count={len(vectors)}, dimensions={[len(v) for v in vectors]}")

    from ai.security.privacy_gateway import sanitize_text
    from ai.rag.retrieval.reranker import rerank_section_candidates
    from evaluation.run_research_experiment import _query_variants
    from evaluation.research_retrieval import retrieve_research

    configs = {}
    for method, filename in CONFIG_FILES.items():
        cfg = json.loads((ROOT / "evaluation/configs" / filename).read_text(encoding="utf-8-sig"))
        if int(cfg.get("top_k", 0)) != 20 or cfg.get("embedding_model") != EXPECTED_MODEL or int(cfg.get("expected_embedding_dimension", -1)) != EXPECTED_DIM:
            raise RuntimeError(f"Unexpected configuration values for {method}")
        cfg["chroma_db_path"] = str(SNAPSHOT_DB)
        cfg["chroma_collection"] = SNAPSHOT_COLLECTION
        configs[method] = cfg

    run_dir.mkdir(parents=True, exist_ok=False)
    start_utc = datetime.now(timezone.utc).isoformat()
    variants_output = []
    all_outputs: dict[str, list[dict[str, Any]]] = {m: [] for m in METHODS}
    latency: dict[str, list[float]] = {m: [] for m in METHODS}
    failures: list[dict[str, str]] = []
    for case in cases:
        clean = sanitize_text(case["complaint_narrative"]).get("sanitized_text", "")
        variants = _query_variants(clean, 2, True)
        variants_output.append({"case_id": case["case_id"], "variants": [
            {"variant_index": i + 1, "variant_type": "original_sanitized_complaint" if i == 0 else "deterministic_offence_lexicon", "query": q}
            for i, q in enumerate(variants)], "external_llm_used": False})
        for method in METHODS:
            cfg = configs[method]
            queries = [clean] if method in ("E2", "E4") else variants
            began = time.perf_counter()
            individual = []
            all_candidates = []
            try:
                for q_index, query in enumerate(queries, 1):
                    call_start = time.perf_counter()
                    found = retrieve_research(query, top_k=20, retrieval_mode=cfg["retrieval_method"],
                        db_path=SNAPSHOT_DB, collection_name=SNAPSHOT_COLLECTION,
                        embedding_model=EXPECTED_MODEL, expected_dimension=EXPECTED_DIM, ollama_client=local)
                    call_ms = (time.perf_counter() - call_start) * 1000
                    from ai.rag.retrieval.retrieve_bns import get_last_retrieval_diagnostics
                    diag = dict(get_last_retrieval_diagnostics())
                    for rank, item in enumerate(found, 1):
                        all_candidates.append({**item, "query": f"variant-{q_index}", "rank": int(item.get("rank", rank))})
                    individual.append({"variant_index": q_index, "latency_ms": round(call_ms, 3),
                                       "candidate_count": len(found), "diagnostics": diag,
                                       "rankings": [compact(x) for x in found]})
                fused_rows = all_candidates
                fusion_ms = 0.0
                if method in ("E3", "E4"):
                    fuse_started = time.perf_counter()
                    fused_rows = rerank_section_candidates(all_candidates, top_k=20, rrf_k=int(cfg["rrf_k"]))
                    bonus_weight = float(cfg["similarity_bonus_weight"])
                    for item in fused_rows:
                        best_sim = float(item.get("best_similarity", 0.0))
                        item["rrf_component"] = round(float(item.get("section_rrf_score", 0.0)) - .1 * best_sim, 8)
                        item["similarity_bonus_component"] = round(bonus_weight * best_sim, 8)
                        item["section_rrf_score"] = round(item["rrf_component"] + item["similarity_bonus_component"], 6)
                    fused_rows.sort(key=lambda x: x.get("section_rrf_score", 0.0), reverse=True)
                    fusion_ms = (time.perf_counter() - fuse_started) * 1000
                elapsed = (time.perf_counter() - began) * 1000
                latency[method].append(elapsed)
                final = []
                seen = set()
                for rank, item in enumerate(fused_rows, 1):
                    section = str(item.get("section", "")).strip()
                    if not section or section in seen:
                        continue
                    seen.add(section)
                    final.append({"section_id": section, "title": item.get("title", ""), "rank": len(final) + 1,
                        "score": item.get("section_rrf_score", item.get("score")),
                        "distance": item.get("distance", item.get("best_distance")),
                        "rrf_component": item.get("rrf_component"),
                        "similarity_bonus_component": item.get("similarity_bonus_component"),
                        "query_occurrences": item.get("query_occurrences"),
                        "candidate_sources": sorted({str(c.get("retrieval_method", "unknown")) for c in item.get("clauses", [])})})
                    if len(final) == 20:
                        break
                row = {"case_id": case["case_id"], "status": "completed" if len(final) == 20 else "completed_fewer_than_20_sections",
                    "raw_candidates": [compact(x) for x in all_candidates], "individual_queries": individual,
                    "section_top20": final, "top20_complete": len(final) == 20,
                    "total_method_ms": round(elapsed, 3), "fusion_ms": round(fusion_ms, 3),
                    "rrf_k": int(cfg["rrf_k"]) if method != "E2" else None,
                    "similarity_bonus_weight": float(cfg["similarity_bonus_weight"]),
                    "legal_accuracy_metrics": "NOT_COMPUTED_NO_ADJUDICATED_GOLD"}
                all_outputs[method].append(row)
            except Exception as exc:
                failures.append({"method": method, "case_id": case["case_id"], "error_type": type(exc).__name__, "message": str(exc)[:500]})
                all_outputs[method].append({"case_id": case["case_id"], "status": "failed", "error_type": type(exc).__name__,
                    "individual_queries": individual, "raw_candidates": [compact(x) for x in all_candidates],
                    "section_top20": [], "top20_complete": False, "legal_accuracy_metrics": "NOT_COMPUTED_NO_ADJUDICATED_GOLD"})

    (run_dir / "query_variants.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in variants_output), encoding="utf-8")
    output_hashes = {"query_variants.jsonl": sha_file(run_dir / "query_variants.jsonl")}
    for method in METHODS:
        path = run_dir / OUTPUT_FILES[method]
        path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in all_outputs[method]), encoding="utf-8")
        output_hashes[path.name] = sha_file(path)
    with (run_dir / "latency_metrics.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "case_id", "status", "total_method_ms", "fusion_ms", "query_calls", "top20_count"])
        writer.writeheader()
        for method in METHODS:
            for row in all_outputs[method]:
                writer.writerow({"method": method, "case_id": row["case_id"], "status": row["status"],
                    "total_method_ms": row.get("total_method_ms", "N/A"), "fusion_ms": row.get("fusion_ms", "N/A"),
                    "query_calls": len(row.get("individual_queries", [])), "top20_count": len(row.get("section_top20", []))})
            vals = latency[method]
            writer.writerow({"method": method, "case_id": "AGGREGATE", "status": "descriptive_only" if vals else "N/A",
                "total_method_ms": f"mean={statistics.mean(vals):.3f};median={statistics.median(vals):.3f}" if vals else "N/A",
                "fusion_ms": "N/A", "query_calls": "N/A", "top20_count": "N/A"})
    output_hashes["latency_metrics.csv"] = sha_file(run_dir / "latency_metrics.csv")
    (run_dir / "experiment_configuration.json").write_text(json.dumps({"configs": configs, "snapshot_db": str(SNAPSHOT_DB),
        "snapshot_collection": SNAPSHOT_COLLECTION, "model": EXPECTED_MODEL, "model_digest": digest,
        "config_source_sha256": {m: sha_file(ROOT / "evaluation/configs" / CONFIG_FILES[m]) for m in METHODS},
        "embedding_dimension": EXPECTED_DIM, "external_llm_calls": 0, "gold_labels_read": False}, indent=2) + "\n", encoding="utf-8")
    output_hashes["experiment_configuration.json"] = sha_file(run_dir / "experiment_configuration.json")

    current_protected = {str(p.relative_to(ROOT)): sha_file(p) for p in protected}
    if current_protected != protected_hashes:
        raise RuntimeError("A protected E1 or prior manifest file changed during execution")
    if any(sha_file(p) != EXPECTED_PACKET_SHA256 for p in PACKETS):
        raise RuntimeError("A v2 packet changed during execution")
    # Snapshot is checked again locally, without opening production or source research DBs.
    after_data = collection.get(include=["documents", "metadatas", "embeddings"])
    after_rows = [{"id": str(after_data["ids"][i]), "document": after_data["documents"][i] or "",
                   "metadata": after_data["metadatas"][i] or "",
                   "embedding": [float(v) for v in after_data["embeddings"][i]]} for i in range(len(after_data["ids"]))]
    if record_digest(after_rows) != snapshot_hash:
        raise RuntimeError("Isolated snapshot changed during E2-E4")
    manifest = {"status": "EXPLORATORY_STEP4B", "run_id": run_id, "started_utc": start_utc,
        "completed_utc": datetime.now(timezone.utc).isoformat(), "model": EXPECTED_MODEL, "model_digest": digest,
        "embedding_dimension": EXPECTED_DIM, "embedding_test_dimensions": [len(vectors[0])],
        "snapshot_db": str(SNAPSHOT_DB), "snapshot_collection": SNAPSHOT_COLLECTION,
        "snapshot_record_content_sha256": snapshot_hash, "snapshot_records": 536, "snapshot_sections": 358,
        "query_packet_sha256": packet_hashes, "query_cases": 8,
        "completion_counts": {m: sum(x["status"] == "completed" for x in all_outputs[m]) for m in METHODS},
        "top20_counts": {m: sum(x.get("top20_complete") is True for x in all_outputs[m]) for m in METHODS},
        "latency_ms": {m: {"mean": statistics.mean(latency[m]) if latency[m] else None,
                            "median": statistics.median(latency[m]) if latency[m] else None,
                            "per_case": latency[m]} for m in METHODS},
        "failures": failures, "protected_prior_hashes_before_after": protected_hashes,
        "external_llm_calls": 0, "gold_labels_used": False, "accuracy_metrics_computed": False,
        "official_benchmark_status": "BLOCKED", "output_sha256": output_hashes}
    manifest_path = run_dir / "step4b_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": manifest["status"], "run_dir": str(run_dir),
        "completion_counts": manifest["completion_counts"], "top20_counts": manifest["top20_counts"],
        "model_digest": digest, "manifest": str(manifest_path)}, indent=2))
    return 0 if all(v == 8 for v in manifest["completion_counts"].values()) else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({"status": "BLOCKED_OR_FAILED", "error_type": type(exc).__name__, "message": str(exc)}, indent=2), file=sys.stderr)
        raise SystemExit(2)
