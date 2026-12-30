"""Produce a category/case error audit from one saved evaluation artifact."""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def parent_section(value):
    match = re.match(r"\s*(\d+)", str(value or ""))
    return match.group(1) if match else ""


def audit(prediction_path: Path, csv_path: Path, markdown_path: Path):
    records = json.loads(prediction_path.read_text(encoding="utf-8"))
    output = []
    for case in records:
        expected = {parent_section(s) for s in case.get("expected_supported", []) if parent_section(s)}
        predicted = {parent_section(s) for s in case.get("predicted_supported", []) if parent_section(s)}
        retrieved = {parent_section(s) for s in case.get("ranked_retrieval_sections", []) if parent_section(s)}
        analysis_sections = {parent_section(item.get("section")) for item in case.get("raw_analysis", []) if parent_section(item.get("section"))}
        missing = sorted(expected - predicted)
        failure_modes = []
        for section in missing:
            if section not in retrieved:
                failure_modes.append(f"retrieval_miss:{section}")
            elif section not in analysis_sections:
                failure_modes.append(f"not_in_analysis_output:{section}")
            else:
                failure_modes.append(f"analysis_decision_miss:{section}")
        tp = len(expected & predicted)
        fp = len(predicted - expected)
        precision = f"{tp / (tp + fp):.4f}" if tp + fp else "N/A (no predicted supported sections)"
        recall = f"{tp / len(expected):.4f}" if expected else "N/A (no supported labels)"
        output.append({
            "case_id": case.get("id", ""),
            "category": case.get("category", ""),
            "evaluation_mode": case.get("evaluation_mode", "unknown"),
            "retrieval_backend_status": case.get("retrieval_backend_status", "not_recorded"),
            "expected_supported": ";".join(sorted(expected)),
            "predicted_supported": ";".join(sorted(predicted)),
            "retrieved_sections": ";".join(sorted(retrieved)),
            "analysis_output_sections": ";".join(sorted(analysis_sections)),
            "tp": tp,
            "fp": fp,
            "fn": len(expected - predicted),
            "supported_precision": precision,
            "supported_recall": recall,
            "failure_mode_by_section": ";".join(failure_modes),
            "exact_context_text_persisted": "no",
        })
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0].keys()))
        writer.writeheader()
        writer.writerows(output)

    counts = Counter()
    for row in output:
        for mode in row["failure_mode_by_section"].split(";"):
            if mode:
                counts[mode.split(":", 1)[0]] += 1
    lines = [
        "# Per-category benchmark error breakdown", "",
        f"Source artifact: `{prediction_path}`.",
        f"Evaluation mode: `{output[0]['evaluation_mode'] if output else 'N/A'}`.",
        f"Cases: {len(output)}. This is a deterministic offline baseline artifact.",
        "Failure attribution uses stored retrieval ranks and returned `raw_analysis` sections. The exact prompt context text was not persisted, so the report does not claim a context-window omission unless the expected section is absent from the retrieval ranks.",
        "", "## Failure counts", "",
        "| Failure mode | Supported-section misses |", "|---|---:|",
    ]
    lines.extend(f"| {mode} | {count} |" for mode, count in sorted(counts.items()))
    lines.extend(["", "## Requested categories", "", "| Category | Case | Retrieval | Retrieved expected sections | Analysis output sections | Precision | Recall | Failure attribution |", "|---|---|---|---|---|---:|---:|---|"])
    for row in output:
        if row["category"].casefold() in {"wrongful restraint", "cheating", "robbery"}:
            targets = set(row["expected_supported"].split(";")) - {""}
            retrieved = set(row["retrieved_sections"].split(";")) - {""}
            hit = ";".join(sorted(targets & retrieved)) or "none"
            lines.append(
                f"| {row['category']} | {row['case_id']} | {row['retrieval_backend_status']} | {hit} | {row['analysis_output_sections'] or 'none'} | {row['supported_precision']} | {row['supported_recall']} | {row['failure_mode_by_section'] or 'none'} |"
            )
    lines.extend([
        "", "Precision is N/A when a case has no predicted supported section; a zero precision value is not substituted.",
        "The source pilot has one case per category. These rows are diagnostic observations, not category-generalization estimates.",
    ])
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", type=Path, default=ROOT / "ablations" / "hybrid_rrf_offline" / "predictions.json")
    parser.add_argument("--csv", type=Path, default=ROOT / "per_category_error_breakdown.csv")
    parser.add_argument("--markdown", type=Path, default=ROOT / "per_category_error_breakdown.md")
    args = parser.parse_args()
    rows = audit(args.predictions, args.csv, args.markdown)
    print(f"Audited {len(rows)} saved cases; wrote {args.csv} and {args.markdown}.")
