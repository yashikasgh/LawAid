import json
import csv
import sys
import re
import math
from pathlib import Path
from typing import Dict, List, Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def normalize_sec(sec_str: str) -> str:
    """Normalize section string for exact matching (e.g. '303(2)' -> '303', 'BNS 134' -> '134')."""
    s = str(sec_str).strip()
    m = re.search(r'\d+', s)
    return m.group(0) if m else s


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = max(0, math.ceil((pct / 100) * len(ordered)) - 1)
    return ordered[index]


def run_metrics_evaluation(prediction_path: Path | None = None, output_dir: Path | None = None):
    pred_path = prediction_path or PROJECT_ROOT / "evaluation" / "predictions.json"
    if not pred_path.exists():
        print(f"Error: Predictions file not found at {pred_path}. Run run_evaluation.py first.")
        sys.exit(1)

    with open(pred_path, "r", encoding="utf-8") as f:
        predictions = json.load(f)
    output_dir = output_dir or PROJECT_ROOT / "evaluation"
    output_dir.mkdir(parents=True, exist_ok=True)
    retrieval_metrics_available = any(
        "ranked_retrieval_sections" in case and case.get("retrieval_metrics_status") != "unavailable"
        for case in predictions
    )
    provider_trace_available = any("provider_trace" in case for case in predictions)

    total_cases = len(predictions)

    total_tp = 0
    total_fp = 0
    total_fn = 0

    exact_matches = 0
    uncertain_tp = 0
    uncertain_fp = 0
    uncertain_fn = 0

    csv_rows = []
    case_summaries = []

    retrieval_failures = []
    reasoning_failures = []
    missing_fact_failures = []
    retrieval_recall_at_5_total = 0.0
    retrieval_recall_at_10_total = 0.0
    retrieval_mrr_total = 0.0
    retrieval_metric_cases = 0
    latencies = []
    redaction_costs = []
    provider_failures = 0
    provider_cooldown_skips = 0

    # Category performance mapping
    category_results = {}

    for case in predictions:
        cid = case["id"]
        category = case.get("category", "General")
        exp_supp_raw = case.get("expected_supported", [])
        exp_unc_raw = case.get("expected_uncertain", [])
        pred_supp_raw = case.get("predicted_supported", [])
        pred_unc_raw = case.get("predicted_uncertain", [])
        retrieval_sections = [normalize_sec(s) for s in case.get("ranked_retrieval_sections", [])]
        retrieval_targets = set(normalize_sec(s) for s in exp_supp_raw + exp_unc_raw)
        case_retrieval_available = (
            "ranked_retrieval_sections" in case
            and case.get("retrieval_metrics_status") != "unavailable"
        )
        retrieval_recall_at_5 = (
            len(retrieval_targets.intersection(retrieval_sections[:5])) / len(retrieval_targets)
            if retrieval_targets else 0.0
        )
        retrieval_recall_at_10 = (
            len(retrieval_targets.intersection(retrieval_sections[:10])) / len(retrieval_targets)
            if retrieval_targets else 0.0
        )
        retrieval_first_rank = next(
            (rank for rank, section in enumerate(retrieval_sections, 1) if section in retrieval_targets),
            None,
        )
        retrieval_mrr = 1 / retrieval_first_rank if retrieval_first_rank else 0.0
        if case_retrieval_available:
            retrieval_recall_at_5_total += retrieval_recall_at_5
            retrieval_recall_at_10_total += retrieval_recall_at_10
            retrieval_mrr_total += retrieval_mrr
            retrieval_metric_cases += 1
        if isinstance(case.get("latency_seconds"), (float, int)):
            latencies.append(float(case["latency_seconds"]))
        if isinstance(case.get("privacy_redaction_ms"), (float, int)):
            redaction_costs.append(float(case["privacy_redaction_ms"]))
        for trace in case.get("provider_trace", []):
            if trace.get("status") == "failed":
                provider_failures += 1
            if trace.get("status") == "skipped" and "cooldown" in str(trace.get("reason", "")).lower():
                provider_cooldown_skips += 1

        # Normalized sets for matching
        exp_supp = set(normalize_sec(s) for s in exp_supp_raw)
        exp_unc = set(normalize_sec(s) for s in exp_unc_raw)
        pred_supp = set(normalize_sec(s) for s in pred_supp_raw)
        pred_unc = set(normalize_sec(s) for s in pred_unc_raw)

        # TP, FP, FN calculation
        tp_set = pred_supp.intersection(exp_supp)
        fp_set = pred_supp.difference(exp_supp)
        fn_set = exp_supp.difference(pred_supp)

        tp = len(tp_set)
        fp = len(fp_set)
        fn = len(fn_set)

        total_tp += tp
        total_fp += fp
        total_fn += fn

        # Uncertainty TP, FP, FN
        u_tp_set = pred_unc.intersection(exp_unc)
        u_fp_set = pred_unc.difference(exp_unc)
        u_fn_set = exp_unc.difference(pred_unc)

        uncertain_tp += len(u_tp_set)
        uncertain_fp += len(u_fp_set)
        uncertain_fn += len(u_fn_set)

        # Exact match logic (both supported sets match exactly)
        is_exact = (pred_supp == exp_supp)
        if is_exact:
            exact_matches += 1

        # Track Category stats
        if category not in category_results:
            category_results[category] = {"total": 0, "exact": 0, "tp": 0, "fp": 0, "fn": 0, "uncertainty_fn": 0, "retrieval_misses": 0}
        category_results[category]["total"] += 1
        if is_exact:
            category_results[category]["exact"] += 1
        category_results[category]["tp"] += tp
        category_results[category]["fp"] += fp
        category_results[category]["fn"] += fn
        category_results[category]["uncertainty_fn"] += len(u_fn_set)

        # Failure diagnosis
        raw_items = case.get("raw_analysis", [])
        all_retrieved_sections = set(retrieval_sections)
        if not all_retrieved_sections:
            all_retrieved_sections = {
                normalize_sec(item.get("section", "")) for item in raw_items
                if normalize_sec(item.get("section", ""))
            }

        if case_retrieval_available:
            for fn_sec in fn_set:
                if fn_sec not in all_retrieved_sections:
                    retrieval_failures.append((cid, fn_sec, category))
                    category_results[category]["retrieval_misses"] += 1
                else:
                    reasoning_failures.append((cid, fn_sec, category))

        if exp_unc and not pred_unc:
            missing_fact_failures.append((cid, list(exp_unc), category))

        csv_rows.append({
            "Case_ID": cid,
            "Category": category,
            "Expected_Supported": ", ".join(exp_supp_raw),
            "Predicted_Supported": ", ".join(pred_supp_raw),
            "Expected_Uncertain": ", ".join(exp_unc_raw),
            "Predicted_Uncertain": ", ".join(pred_unc_raw),
            "TP": tp,
            "FP": fp,
            "FN": fn,
            "Exact_Match": "PASS" if is_exact else "FAIL",
            "Retrieval_Recall_At_5": f"{retrieval_recall_at_5:.4f}" if case_retrieval_available else "N/A",
            "Retrieval_Recall_At_10": f"{retrieval_recall_at_10:.4f}" if case_retrieval_available else "N/A",
            "Retrieval_MRR": f"{retrieval_mrr:.4f}" if case_retrieval_available else "N/A",
            "Evaluation_Mode": case.get("evaluation_mode", "unknown"),
            "Retrieval_Backend_Status": case.get("retrieval_backend_status", "not_recorded"),
            "Analysis_Status": case.get("analysis_status", case.get("pipeline_status", "not_recorded")),
            "NER_Mode": case.get("ner_mode", "not_recorded"),
            "Privacy_Name_NER_Status": case.get("privacy_name_ner_status", "not_recorded"),
            "Query_Generation_Mode": case.get("query_generation_mode", "not_recorded"),
            "Latency_Seconds": case.get("latency_seconds", "N/A"),
            "Privacy_Redaction_ms": case.get("privacy_redaction_ms", "N/A"),
            "Provider_Trace_Status": case.get("provider_trace_status", "not_recorded"),
            "Provider_Trace_Count": len(case.get("provider_trace", [])),
        })

        case_summaries.append({
            "id": cid,
            "category": category,
            "incident": case["incident"],
            "exp_supp": sorted(list(exp_supp)),
            "pred_supp": sorted(list(pred_supp)),
            "tp": sorted(list(tp_set)),
            "fp": sorted(list(fp_set)),
            "fn": sorted(list(fn_set)),
            "is_exact": is_exact
        })

    # Save CSV
    csv_path = output_dir / "evaluation_results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "Case_ID", "Category", "Expected_Supported", "Predicted_Supported",
            "Expected_Uncertain", "Predicted_Uncertain", "TP", "FP", "FN", "Exact_Match",
            "Retrieval_Recall_At_5", "Retrieval_Recall_At_10", "Retrieval_MRR", "Evaluation_Mode",
            "Retrieval_Backend_Status", "Analysis_Status", "NER_Mode", "Privacy_Name_NER_Status",
            "Query_Generation_Mode", "Latency_Seconds", "Privacy_Redaction_ms",
            "Provider_Trace_Status", "Provider_Trace_Count",
        ])
        writer.writeheader()
        writer.writerows(csv_rows)

    # Compute Global Metrics
    precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

    exact_match_acc = exact_matches / total_cases if total_cases > 0 else 0.0
    mean_retrieval_recall_at_5 = retrieval_recall_at_5_total / retrieval_metric_cases if retrieval_metric_cases else 0.0
    mean_retrieval_recall_at_10 = retrieval_recall_at_10_total / retrieval_metric_cases if retrieval_metric_cases else 0.0
    mean_retrieval_mrr = retrieval_mrr_total / retrieval_metric_cases if retrieval_metric_cases else 0.0
    fp_rate = total_fp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    fn_rate = total_fn / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0

    u_precision = uncertain_tp / (uncertain_tp + uncertain_fp) if (uncertain_tp + uncertain_fp) > 0 else 0.0
    u_recall = uncertain_tp / (uncertain_tp + uncertain_fn) if (uncertain_tp + uncertain_fn) > 0 else 0.0
    u_f1 = 2 * (u_precision * u_recall) / (u_precision + u_recall) if (u_precision + u_recall) > 0 else 0.0

    # Strongest / Weakest Categories
    cat_perf = []
    for cat, data in category_results.items():
        c_p = data["tp"] / (data["tp"] + data["fp"]) if (data["tp"] + data["fp"]) > 0 else 0.0
        c_r = data["tp"] / (data["tp"] + data["fn"]) if (data["tp"] + data["fn"]) > 0 else 0.0
        c_f1 = 2 * (c_p * c_r) / (c_p + c_r) if (c_p + c_r) > 0 else 0.0
        cat_perf.append((cat, data["total"], data["exact"], c_p, c_r, c_f1))

    cat_perf.sort(key=lambda x: x[5], reverse=True)
    strongest_cats = [c for c in cat_perf if c[5] >= 0.8]
    weakest_cats = [c for c in cat_perf if c[5] < 0.8]

    # Generate evaluation_report.md
    report_path = output_dir / "evaluation_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# LawAid AI Legal Accuracy Evaluation Report\n\n")
        f.write(f"**Total Benchmark Cases**: {total_cases}\n")
        modes = sorted(set(case.get("evaluation_mode", "unknown") for case in predictions))
        f.write(f"**Evaluation Mode(s)**: {', '.join(modes)}\n")
        unavailable_retrieval_cases = sum(case.get("retrieval_metrics_status") == "unavailable" for case in predictions)
        retrieval_method_note = (
            f"Retrieval metrics use measured candidate ranks; {unavailable_retrieval_cases} cases were marked N/A because their retrieval backend was unavailable."
            if retrieval_metrics_available else
            "Retrieval metrics are N/A because no measured retrieval backend was available in this prediction artifact."
        )
        f.write(f"**Evaluation Methodology**: BNS RAG evaluation over {total_cases} cases; generation mode is reported above. {retrieval_method_note}\n\n")
        backend_status_counts = {}
        for case in predictions:
            status = case.get("retrieval_backend_status", "not_recorded")
            backend_status_counts[status] = backend_status_counts.get(status, 0) + 1
        f.write(f"**Retrieval backend statuses**: {', '.join(f'{key}={value}' for key, value in sorted(backend_status_counts.items()))}\n\n")
        if unavailable_retrieval_cases == total_cases and total_cases:
            f.write("**Evaluation limitation**: no retrieval backend returned a usable candidate set. Section-classification counts below describe empty-context pipeline output and must not be read as model-quality scores.\n\n")
        unavailable_analysis_cases = sum(case.get("analysis_status") in {"analysis_unavailable", "execution_failed"} for case in predictions)
        if unavailable_analysis_cases:
            f.write(f"**Generation limitation**: {unavailable_analysis_cases}/{total_cases} cases did not complete legal analysis; section-classification metrics include unavailable-provider output and are not a valid generation-quality estimate.\n\n")

        f.write("## 1. Executive Summary Metrics\n\n")
        f.write("| Metric | Value |\n")
        f.write("| :--- | :---: |\n")
        f.write(f"| **True Positives (TP)** | {total_tp} |\n")
        f.write(f"| **False Positives (FP)** | {total_fp} |\n")
        f.write(f"| **False Negatives (FN)** | {total_fn} |\n")
        f.write(f"| **Precision (Micro)** | {precision:.4f} ({precision*100:.2f}%) |\n")
        f.write(f"| **Recall (Micro)** | {recall:.4f} ({recall*100:.2f}%) |\n")
        f.write(f"| **F1 Score (Micro)** | {f1:.4f} ({f1*100:.2f}%) |\n")
        f.write(f"| **Exact-Match Accuracy** | {exact_match_acc:.4f} ({exact_match_acc*100:.2f}%) [{exact_matches}/{total_cases}] |\n")
        if retrieval_metrics_available:
            f.write(f"| **Retrieval Recall@5 (macro)** | {mean_retrieval_recall_at_5:.4f} ({mean_retrieval_recall_at_5*100:.2f}%) |\n")
            f.write(f"| **Retrieval Recall@10 (macro)** | {mean_retrieval_recall_at_10:.4f} ({mean_retrieval_recall_at_10*100:.2f}%) |\n")
            f.write(f"| **Retrieval MRR (macro)** | {mean_retrieval_mrr:.4f} |\n")
        else:
            f.write("| **Retrieval Recall@5 / @10 / MRR** | Not available in this prediction artifact |\n")
        latency_summary = f"{percentile(latencies, 50):.3f} / {percentile(latencies, 95):.3f}" if latencies else "Not recorded"
        redaction_summary = f"{percentile(redaction_costs, 50):.3f} / {percentile(redaction_costs, 95):.3f}" if redaction_costs else "Not recorded"
        f.write(f"| **End-to-end latency p50 / p95 (s)** | {latency_summary} |\n")
        f.write(f"| **PII redaction cost p50 / p95 (ms)** | {redaction_summary} |\n")
        provider_summary = f"{provider_failures} / {provider_cooldown_skips}" if provider_trace_available else "Not recorded"
        f.write(f"| **Provider failures / cooldown skips** | {provider_summary} |\n")
        f.write(f"| **False-Positive Rate** | {fp_rate:.4f} ({fp_rate*100:.2f}%) |\n")
        f.write(f"| **False-Negative Rate** | {fn_rate:.4f} ({fn_rate*100:.2f}%) |\n")
        f.write(f"| **Uncertainty F1 Score** | {u_f1:.4f} ({u_f1*100:.2f}%) |\n\n")

        f.write("## 2. Category Performance Breakdown\n\n")
        f.write("| Category | Total Cases | Exact Matches | Precision | Recall | F1 Score |\n")
        f.write("| :--- | :---: | :---: | :---: | :---: | :---: |\n")
        for cat, total, exact, c_p, c_r, c_f1 in cat_perf:
            f.write(f"| {cat} | {total} | {exact} | {c_p*100:.1f}% | {c_r*100:.1f}% | **{c_f1*100:.1f}%** |\n")
        f.write("\n")

        f.write("### Per-category failure counts\n\n")
        f.write("| Category | Supported FN | FP | Uncertainty FN | Retrieval misses among supported FN |\n")
        f.write("| :--- | ---: | ---: | ---: | ---: |\n")
        for cat, data in sorted(category_results.items()):
            f.write(f"| {cat} | {data['fn']} | {data['fp']} | {data['uncertainty_fn']} | {data['retrieval_misses']} |\n")
        f.write("\n")

        f.write("## 3. Error & Failure Diagnostic Analysis\n\n")
        f.write(f"- **Retrieval Failures**: {len(retrieval_failures)} measured instances (expected section not present in candidate pool).\n")
        for cid, sec, cat in retrieval_failures:
            f.write(f"  - Case {cid} ({cat}): Section {sec} failed retrieval.\n")

        f.write(f"- **Generation/Evaluator Failures**: {len(reasoning_failures)} measured instances (section was retrieved but omitted from supported predictions).\n")
        for cid, sec, cat in reasoning_failures:
            f.write(f"  - Case {cid} ({cat}): Section {sec} was retrieved but not marked supported.\n")

        f.write(f"- **Missing-Fact Handling Failures**: {len(missing_fact_failures)} instances.\n")
        for cid, secs, cat in missing_fact_failures:
            f.write(f"  - Case {cid} ({cat}): Expected uncertainty for {secs} missed.\n")

        f.write("\n## 4. Evaluation Interpretation\n\n")
        modes = sorted({str(case.get("evaluation_mode", "unknown")) for case in predictions})
        f.write(f"These metrics describe the saved prediction artifact in mode(s): `{', '.join(modes)}`. They are descriptive pilot results, not a claim of deployment-level legal accuracy. Review retrieval and generation limitations above before comparison or publication.\n")

    # Print summary to console
    print("\n" + "=" * 90)
    print("BENCHMARK METRICS SUMMARY REPORT")
    print("=" * 90)
    print(f"Total Benchmark Cases : {total_cases}")
    print(f"True Positives (TP)   : {total_tp}")
    print(f"False Positives (FP)  : {total_fp}")
    print(f"False Negatives (FN)  : {total_fn}")
    print(f"Precision             : {precision:.4f} ({precision*100:.2f}%)")
    print(f"Recall                : {recall:.4f} ({recall*100:.2f}%)")
    print(f"F1 Score              : {f1:.4f} ({f1*100:.2f}%)")
    print(f"Exact-Match Accuracy  : {exact_match_acc:.4f} ({exact_match_acc*100:.2f}%) [{exact_matches}/{total_cases}]")
    print(f"False Positive Rate   : {fp_rate:.4f} ({fp_rate*100:.2f}%)")
    print(f"False Negative Rate   : {fn_rate:.4f} ({fn_rate*100:.2f}%)")
    print(f"Uncertainty F1 Score  : {u_f1:.4f} ({u_f1*100:.2f}%)")
    print("=" * 90)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Compute classification and retrieval metrics from predictions JSON.")
    parser.add_argument("--predictions", type=Path)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    run_metrics_evaluation(args.predictions, args.output_dir)
