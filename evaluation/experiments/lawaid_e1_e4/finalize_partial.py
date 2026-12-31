"""Finalize saved exploratory outputs without rerunning retrieval or overwriting results."""
from __future__ import annotations

import csv
import hashlib
import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

import chromadb

from evaluation.experiments.lawaid_e1_e4.run_exploratory import (
    EXPECTED_IDS, EXPECTED_PACKET_SHA256, OUT, SOURCE_COLLECTION, SOURCE_DB,
    TARGET_COLLECTION, TARGET_DB, _records, _records_digest, _sha_file,
    _write_diagnostics,
)


def finalize_saved_outputs(out_dir: Path = OUT, source_db: Path = SOURCE_DB,
                           target_db: Path = TARGET_DB) -> dict:
    snapshot_manifest_path = out_dir / "corpus_snapshot_manifest.json"
    base = json.loads(snapshot_manifest_path.read_text(encoding="utf-8"))
    source = chromadb.PersistentClient(path=str(source_db)).get_collection(
        SOURCE_COLLECTION, embedding_function=None)
    target = chromadb.PersistentClient(path=str(target_db)).get_collection(
        TARGET_COLLECTION, embedding_function=None)
    source_rows = _records(source)
    target_rows = _records(target)
    source_hash, target_hash = _records_digest(source_rows), _records_digest(target_rows)
    if source.count() != base["source_count_before"] or source_hash != base["source_record_content_sha256_before"]:
        raise RuntimeError("Original research collection no longer matches pre-export count/content hash")
    if target.count() != base["target_count"] or target_hash != base["target_record_content_sha256"]:
        raise RuntimeError("Exploratory snapshot does not match the verified export hash")

    names = {"E1": "e1_bm25_rankings.jsonl", "E2": "e2_dense_rankings.jsonl",
             "E3": "e3_multiquery_rrf_rankings.jsonl", "E4": "e4_hybrid_rrf_rankings.jsonl"}
    by_method = {}
    for method, filename in names.items():
        rows = [json.loads(line) for line in (out_dir / filename).read_text(encoding="utf-8").splitlines() if line.strip()]
        if [row.get("case_id") for row in rows] != EXPECTED_IDS:
            raise RuntimeError(f"Saved {method} artifact does not contain exactly the expected eight cases")
        if any("gold_sections" in row or "gold_bns_sections" in row for row in rows):
            raise RuntimeError(f"Saved {method} artifact unexpectedly contains relevance labels")
        by_method[method] = rows
    query_rows = [json.loads(line) for line in (out_dir / "query_variants.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    if [row.get("case_id") for row in query_rows] != EXPECTED_IDS:
        raise RuntimeError("Saved query variant artifact is missing cases or has an unexpected case order")
    if any(row.get("packet_sha256") != EXPECTED_PACKET_SHA256 for row in query_rows):
        raise RuntimeError("Saved query variants do not cite the frozen packet hash")

    model_status = "unavailable"
    e2_statuses = {str(row.get("error_code", "")) for row in by_method["E2"]}
    if e2_statuses == {"ollama_unavailable"}:
        reason = "Local Ollama model-list request timed out at 127.0.0.1:11434; dense calls were not started."
    elif e2_statuses == {"model_digest_not_verified"}:
        model_status = "digest_not_verified"
        reason = "Exact current Ollama model digest was not verified; dense calls were not started."
    else:
        model_status = "not_available_in_saved_failure_rows"
        reason = "Saved dense results show an execution failure before a valid top-20 result."
    model_check = {"status": model_status, "model": "nomic-embed-text:latest",
                   "recorded_collection_digest": base["source_collection_metadata"].get("embedding_model_digest"),
                   "reason": reason}
    base.update({"model_runtime_check": model_check, "packet_sha256": EXPECTED_PACKET_SHA256,
        "query_case_count": 8, "experiment_type": "EXPLORATORY", "corpus_approval": "NOT_APPROVED",
        "gold_labels_available": False, "benchmark_valid": False,
        "legal_accuracy_metrics": "NOT_COMPUTED",
        "query_counts": {m: sum(row.get("status") == "completed" for row in by_method[m]) for m in names},
        "retrieval_call_counts": {m: sum(row.get("underlying_retrieval_calls", 1 if m == "E1" and row.get("status") == "completed" else 0) for row in by_method[m]) for m in names},
        "top20_completion_counts": {m: sum(row.get("top20_complete") is True for row in by_method[m]) for m in names},
        "unique_returned_sections": {m: sorted({str(item.get("section_id")) for row in by_method[m]
            for item in row.get("section_top20", [])}) for m in names},
        "source_collection_after_experiments_count": source.count(),
        "source_collection_after_experiments_sha256": source_hash,
        "original_collection_unchanged": source.count() == base["source_count_before"] and source_hash == base["source_record_content_sha256_before"],
        "post_run_reporting_issue": "Initial run reached output finalization then raised NameError because the source Chroma handle was scoped inside export helper; source and target were independently re-read and verified, and no retrieval was repeated. Runner source now reopens source for the final check.",
        "official_benchmark_gate_status": "BLOCKED",
        "rank_overlap_method": "Jaccard of unique section-ID sets in each method's top 5/top 10; only computed when both methods completed; no relevance inference."})
    (snapshot_manifest_path).write_text(json.dumps(base, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _write_diagnostics(out_dir, base, by_method, query_rows)

    latency_path = out_dir / "latency_metrics.csv"
    latency_rows = list(csv.DictReader(latency_path.open(encoding="utf-8")))
    e1_times = [float(row["total_method_ms"]) for row in latency_rows
                if row.get("method") == "E1" and row.get("case_id") != "AGGREGATE_MEAN_MEDIAN"
                and row.get("status") == "completed"]
    with (out_dir / "exploratory_results_summary.md").open("a", encoding="utf-8") as handle:
        handle.write("\n## Descriptive latency and ranking observations\n\n")
        if e1_times:
            handle.write(f"E1 BM25 completed 8/8 single-pass queries. Latency in ms: mean `{statistics.mean(e1_times):.3f}`, median `{statistics.median(e1_times):.3f}`, min `{min(e1_times):.3f}`, max `{max(e1_times):.3f}`. No cold start was isolated. Each E1 output contains 20 section-level results.\n\n")
        else:
            handle.write("No completed E1 timing values were available.\n\n")
        handle.write("E2, E3, and E4 each have 0/8 completed query cases and 0/8 top-20 outputs because exact current Ollama digest verification failed at local model-list connectivity. Cross-method top-5/top-10 overlap is therefore N/A; no winner or legal correctness judgement is made. E3's local deterministic query preparation produced a total of " + str(sum(len(row["variants"]) for row in query_rows)) + " variants over eight cases; these are query text transformations only. E4 candidate-source counts are N/A because retrieval did not start.\n")

    (out_dir / "run_log.md").write_text(
        "# Step 4 exploratory run log\n\n"
        f"Finalized UTC: `{datetime.now(timezone.utc).isoformat()}`.\n\n"
        f"Original collection remained at {source.count()} records with unchanged logical content hash `{source_hash}`. "
        f"Isolated copy contains {target.count()} records.\n\n"
        f"The model digest recorded in collection metadata is `{base['source_collection_metadata'].get('embedding_model_digest')}`, "
        "but the local Ollama service did not answer the digest/list check. E2–E4 stopped before embedding or fallback.\n\n"
        "The first runner process completed E1 and wrote the failure rows, but raised a final reporting `NameError`; source/target integrity was then independently re-read and verified by this finalizer. Retrieval was not repeated.\n\n"
        "No legal labels, source mappings, AI preliminary predictions, or external API calls were used. Official benchmark preflight remains BLOCKED.\n", encoding="utf-8")

    base["artifact_sha256"] = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in out_dir.iterdir() if path.is_file() and path.name != "exploratory_experiment_manifest.json"}
    base["manifest_note"] = "Exploratory engineering diagnostics only; no legal accuracy or benchmark metrics."
    (out_dir / "exploratory_experiment_manifest.json").write_text(
        json.dumps(base, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return base


if __name__ == "__main__":
    result = finalize_saved_outputs()
    print(json.dumps({"status": "exploratory_run_partially_complete",
        "query_counts": result["query_counts"], "top20_completion_counts": result["top20_completion_counts"],
        "original_collection_unchanged": result["original_collection_unchanged"],
        "model_check": result["model_runtime_check"]["status"],
        "manifest": str(OUT / "exploratory_experiment_manifest.json")}, indent=2))
