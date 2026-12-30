"""Validation helpers for human-reviewed BNS retrieval benchmark JSONL.

This module validates records; it never assigns or repairs legal labels.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CANONICAL_PATH = ROOT / "ai/rag/data/processed/bns_sections_enriched.json"
SCHEMA_PATH = ROOT / "evaluation/datasets/schema.json"
REQUIRED = {
    "case_id", "complaint_narrative", "relevant_facts", "gold_bns_sections",
    "annotation_rationale", "offence_category", "ambiguity_or_uncertainty_notes",
    "data_source", "data_provenance", "annotator_ids", "adjudication_status",
    "annotation_status", "annotator_reviews", "insufficient_information", "source_id",
    "source_provenance", "split",
}
ALLOWED_CATEGORIES = {"pending", "simple_single_offence", "multiple_offence", "confusable_provisions",
                      "ambiguous_incomplete", "non_criminal", "informal_noisy", "complex_organised",
                      "ipc_bns_transition", "other"}
ALLOWED_SPLITS = {"development", "locked_test", "unassigned"}


def _norm(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def validate_records(records: list[dict[str, Any]], require_adjudicated: bool = False,
                     canonical_path: Path = CANONICAL_PATH) -> list[str]:
    errors: list[str] = []
    canonical_rows = json.loads(canonical_path.read_text(encoding="utf-8"))
    sections = {str(row.get("number")): str(row.get("title", "")) for row in canonical_rows}
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    ids: set[str] = set()
    narratives: dict[str, str] = {}
    split_by_family: dict[str, str] = {}
    split_by_source: dict[str, str] = {}
    prior_narratives: list[tuple[str, str]] = []
    for index, record in enumerate(records, 1):
        prefix = f"line {index}"
        if not isinstance(record, dict):
            errors.append(f"{prefix}: record must be an object")
            continue
        try:
            import jsonschema
            jsonschema.Draft202012Validator(schema).validate(record)
        except ImportError:
            # The explicit checks below retain required cross-field guarantees
            # if jsonschema is not installed in a minimal environment.
            pass
        except Exception as exc:
            errors.append(f"{prefix}: schema validation failed: {getattr(exc, 'message', str(exc))}")
        missing = sorted(REQUIRED - record.keys())
        if missing:
            errors.append(f"{prefix}: missing required fields: {', '.join(missing)}")
        case_id = str(record.get("case_id", "")).strip()
        if not case_id:
            errors.append(f"{prefix}: case_id must be non-empty")
        elif case_id in ids:
            errors.append(f"{prefix}: duplicate case_id {case_id!r}")
        ids.add(case_id)
        split = record.get("split", "unassigned")
        if split not in ALLOWED_SPLITS:
            errors.append(f"{prefix}: invalid split {split!r}")
        category = record.get("offence_category")
        if not isinstance(category, str) or not category.strip():
            errors.append(f"{prefix}: offence_category must be non-empty text")
        elif category not in ALLOWED_CATEGORIES:
            errors.append(f"{prefix}: invalid offence_category {category!r}")
        family = str(record.get("case_family_id", "")).strip()
        source_id = str(record.get("source_id", "")).strip()
        if family:
            prior_split = split_by_family.setdefault(family, split)
            if prior_split != split:
                errors.append(f"{prefix}: case family {family!r} leaks across splits")
        if source_id:
            prior_split = split_by_source.setdefault(source_id, split)
            if prior_split != split:
                errors.append(f"{prefix}: source_id {source_id!r} leaks across splits")
        elif record.get("annotation_status") != "unannotated":
            errors.append(f"{prefix}: annotated case requires source_id")
        provenance = str(record.get("source_provenance", "")).strip()
        if record.get("annotation_status") != "unannotated" and (not source_id or not provenance):
            errors.append(f"{prefix}: annotated case requires complete source provenance")
        narrative = record.get("complaint_narrative")
        if not isinstance(narrative, str) or not narrative.strip():
            errors.append(f"{prefix}: complaint_narrative must be non-empty text")
        else:
            normalized = _norm(narrative)
            if normalized in narratives:
                errors.append(f"{prefix}: duplicate normalized narrative with {narratives[normalized]}")
            else:
                narratives[normalized] = case_id
            for previous_id, previous_text in prior_narratives:
                if len(normalized) >= 40 and len(previous_text) >= 40 and difflib.SequenceMatcher(None, normalized, previous_text).ratio() >= 0.90:
                    errors.append(f"{prefix}: near-duplicate narrative with {previous_id}; manually review before inclusion")
            prior_narratives.append((case_id, normalized))
        if not isinstance(record.get("relevant_facts", []), list):
            errors.append(f"{prefix}: relevant_facts must be an array")
        labels = record.get("gold_bns_sections", [])
        if not isinstance(labels, list):
            errors.append(f"{prefix}: gold_bns_sections must be an array")
            labels = []
        seen_labels: set[str] = set()
        for label in labels:
            if not isinstance(label, dict):
                errors.append(f"{prefix}: each gold label must contain section_number and section_title")
                continue
            number = str(label.get("section_number", "")).strip()
            title = str(label.get("section_title", "")).strip()
            if not re.fullmatch(r"\d{1,3}(?:\([0-9A-Za-z]+\))?", number):
                errors.append(f"{prefix}: malformed BNS section number {number!r}")
            elif number not in sections:
                errors.append(f"{prefix}: BNS section {number!r} absent from local canonical dataset")
            elif sections[number] != title:
                errors.append(f"{prefix}: title mismatch for BNS section {number!r}")
            if number in seen_labels:
                errors.append(f"{prefix}: duplicate gold BNS section {number!r}")
            seen_labels.add(number)
        status = record.get("annotation_status")
        adjudication = record.get("adjudication_status")
        reviews = record.get("annotator_reviews", [])
        annotators = record.get("annotator_ids", [])
        if not isinstance(reviews, list) or not isinstance(annotators, list):
            errors.append(f"{prefix}: annotator_reviews and annotator_ids must be arrays")
            reviews, annotators = [], []
        review_ids = {str(item.get("annotator_id", "")) for item in reviews if isinstance(item, dict) and item.get("annotator_id")}
        if status in {"independent_review", "adjudicated"}:
            if len(review_ids) < 2 or len(set(map(str, annotators))) < 2:
                errors.append(f"{prefix}: completed independent review requires two distinct annotator submissions")
            if not review_ids.issubset(set(map(str, annotators))):
                errors.append(f"{prefix}: annotator_ids must include each review annotator")
            if any(not isinstance(review, dict) or review.get("blinded_to_models") is not True for review in reviews):
                errors.append(f"{prefix}: every independent review must affirm blinded_to_models=true")
            if any(not isinstance(review, dict) or not review.get("rationale", "").strip() for review in reviews):
                errors.append(f"{prefix}: every independent review requires a rationale")
            proposed = [tuple(sorted(map(str, review.get("proposed_sections", [])))) for review in reviews if isinstance(review, dict)]
            has_disagreement = len(set(proposed)) > 1
            if has_disagreement and adjudication != "adjudicated":
                errors.append(f"{prefix}: disagreement between independent reviews requires adjudication")
        if status == "adjudicated":
            if adjudication != "adjudicated":
                errors.append(f"{prefix}: adjudicated annotation requires adjudication_status=adjudicated")
            if len(set(map(str, annotators))) < 2 or len(review_ids) < 2:
                errors.append(f"{prefix}: adjudicated annotation requires two distinct annotators and reviews")
            if not record.get("adjudication_rationale", "").strip():
                errors.append(f"{prefix}: adjudicated annotation requires adjudication_rationale")
            if labels and record.get("label_origin") != "human_adjudication":
                errors.append(f"{prefix}: gold labels require label_origin=human_adjudication")
        elif labels:
            errors.append(f"{prefix}: final gold labels are allowed only after adjudication")
        if require_adjudicated and status != "adjudicated":
            errors.append(f"{prefix}: record is not adjudicated")
        if record.get("insufficient_information") and labels:
            errors.append(f"{prefix}: insufficient-information case cannot have final gold labels")
    return errors


def validate_split_files(dataset_paths: list[Path]) -> list[str]:
    """Check cross-file ID/family/source leakage and duplicate/near-duplicate narratives."""
    errors: list[str] = []
    global_ids: dict[str, str] = {}
    global_families: dict[str, tuple[str, str]] = {}
    global_sources: dict[str, tuple[str, str]] = {}
    all_records: list[dict[str, Any]] = []
    for path in dataset_paths:
        for record in load_jsonl(path):
            case_id = str(record.get("case_id", ""))
            if case_id in global_ids:
                errors.append(f"case_id {case_id!r} appears in {global_ids[case_id]} and {path}")
            global_ids[case_id] = str(path)
            split = str(record.get("split", path.stem))
            family = str(record.get("case_family_id", "")).strip()
            source = str(record.get("source_id", "")).strip()
            if family and family in global_families and global_families[family][0] != split:
                errors.append(f"case family {family!r} leaks across {global_families[family][0]} and {split}")
            elif family:
                global_families[family] = (split, case_id)
            if source and source in global_sources and global_sources[source][0] != split:
                errors.append(f"source_id {source!r} leaks across {global_sources[source][0]} and {split}")
            elif source:
                global_sources[source] = (split, case_id)
            all_records.append(record)
    errors.extend(validate_records(all_records))
    return errors


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    records = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON on line {line_number}: {exc.msg}") from exc
    return records


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate human-reviewed BNS benchmark JSONL; does not generate labels.")
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--require-adjudicated", action="store_true")
    parser.add_argument("--check-splits", nargs="*", type=Path, help="Also scan multiple JSONL files for cross-split leakage")
    args = parser.parse_args()
    try:
        records = load_jsonl(args.dataset)
    except ValueError as exc:
        print(json.dumps({"status": "invalid", "errors": [str(exc)]}, indent=2))
        return 1
    errors = validate_records(records, args.require_adjudicated)
    if args.check_splits:
        errors.extend(validate_split_files(args.check_splits))
    print(json.dumps({"status": "valid" if not errors else "invalid", "record_count": len(records),
                      "adjudicated_required": args.require_adjudicated, "errors": errors}, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
