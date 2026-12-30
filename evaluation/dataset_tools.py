"""Validation and split helpers for human-annotated benchmark cases.

This module never creates or infers legal labels. A scored split requires
explicit human review metadata on every input case.
"""

import argparse
import json
import random
import re
import unicodedata
from datetime import date
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
REQUIRED_FIELDS = {"id", "category", "incident", "expected_supported", "expected_uncertain"}
REVIEW_FIELDS = {"annotator_1", "annotator_2", "reviewer", "review_status", "adjudication_note"}
REVIEW_LABEL_FIELDS = {
    "annotator_1_supported", "annotator_1_uncertain", "annotator_2_supported",
    "annotator_2_uncertain", "adjudicated_supported", "adjudicated_uncertain",
    "review_date", "source_scenario_id",
}
SECTION_PATTERN = re.compile(r"^\d+(?:\(\d+\))?$")


def _normalise_incident(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def validate_dataset(records: list[dict[str, Any]], require_reviewed: bool = False) -> list[str]:
    errors: list[str] = []
    if not isinstance(records, list):
        return ["Dataset must be a JSON array of objects."]
    seen_ids: set[str] = set()
    seen_incidents: set[str] = set()
    for index, row in enumerate(records):
        prefix = f"row[{index}]"
        if not isinstance(row, dict):
            errors.append(f"{prefix}: expected object")
            continue
        missing = REQUIRED_FIELDS - row.keys()
        if missing:
            errors.append(f"{prefix}: missing fields {sorted(missing)}")
            continue
        case_id = str(row["id"]).strip()
        if not case_id:
            errors.append(f"{prefix}: id must be non-empty")
        elif case_id in seen_ids:
            errors.append(f"{prefix}: duplicate id {case_id}")
        seen_ids.add(case_id)
        incident = row["incident"]
        category = row["category"]
        if not isinstance(incident, str) or not incident.strip():
            errors.append(f"{prefix}: incident must be non-empty text")
        else:
            normalized = _normalise_incident(incident)
            if normalized in seen_incidents:
                errors.append(f"{prefix}: duplicate normalized incident")
            seen_incidents.add(normalized)
        if not isinstance(category, str) or not category.strip():
            errors.append(f"{prefix}: category must be non-empty text")
        for field in ("expected_supported", "expected_uncertain"):
            values = row[field]
            if not isinstance(values, list) or any(not isinstance(x, str) or not SECTION_PATTERN.fullmatch(x) for x in values):
                errors.append(f"{prefix}: {field} must be an array of BNS section strings")
        if isinstance(row.get("expected_supported"), list) and isinstance(row.get("expected_uncertain"), list):
            overlap = set(row["expected_supported"]) & set(row["expected_uncertain"])
            if overlap:
                errors.append(f"{prefix}: supported and uncertain labels overlap: {sorted(overlap)}")
        if require_reviewed:
            absent = (REVIEW_FIELDS | REVIEW_LABEL_FIELDS) - row.keys()
            if absent:
                errors.append(f"{prefix}: missing review fields {sorted(absent)}")
            elif not all(isinstance(row.get(field), str) for field in ("annotator_1", "annotator_2", "reviewer", "review_status", "review_date", "source_scenario_id", "adjudication_note")):
                errors.append(f"{prefix}: review metadata fields must be strings")
            elif (not row["annotator_1"].strip() or not row["annotator_2"].strip() or not row["reviewer"].strip()
                  or row["review_status"] != "approved" or not row["adjudication_note"].strip()
                  or not row["review_date"]):
                errors.append(f"{prefix}: case is not fully reviewed/adjudicated")
            elif not _is_iso_date(row["review_date"]):
                errors.append(f"{prefix}: review_date must use YYYY-MM-DD")
            elif any(not isinstance(row.get(field), list) for field in REVIEW_LABEL_FIELDS - {"review_date", "source_scenario_id"}):
                errors.append(f"{prefix}: independent and adjudicated labels must be arrays")
            elif (row.get("annotator_1_supported") != row["annotator_2_supported"]
                  or row.get("annotator_1_uncertain") != row["annotator_2_uncertain"]):
                if row.get("adjudicated_supported") is None or row.get("adjudicated_uncertain") is None:
                    errors.append(f"{prefix}: annotator disagreement lacks adjudicated labels")
            expected_arrays_valid = all(
                isinstance(row.get(field), list) and all(isinstance(value, str) for value in row[field])
                for field in ("expected_supported", "expected_uncertain")
            )
            adjudicated_arrays_valid = all(
                isinstance(row.get(field), list) and all(isinstance(value, str) for value in row[field])
                for field in ("adjudicated_supported", "adjudicated_uncertain")
            )
            if not absent and expected_arrays_valid and adjudicated_arrays_valid:
                if (set(row["expected_supported"]) != set(row["adjudicated_supported"])
                        or set(row["expected_uncertain"]) != set(row["adjudicated_uncertain"])):
                    errors.append(f"{prefix}: scored labels do not match adjudicated labels")
    return errors


def _is_iso_date(value: str) -> bool:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def deduplicate_dataset(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    """Remove only exact narrative/label duplicates; reject conflicting duplicates."""
    unique: list[dict[str, Any]] = []
    duplicates: list[dict[str, str]] = []
    by_id: dict[str, dict[str, Any]] = {}
    by_incident: dict[str, dict[str, Any]] = {}
    for row in records:
        if not isinstance(row, dict):
            raise ValueError("Cannot deduplicate a non-object record")
        case_id = str(row.get("id", "")).strip()
        incident = row.get("incident")
        if not case_id or not isinstance(incident, str) or not incident.strip():
            raise ValueError("Cannot deduplicate a record without a non-empty id and incident")
        normalized = _normalise_incident(incident)
        existing = by_id.get(case_id) or by_incident.get(normalized)
        if existing is None:
            unique.append(row)
            by_id[case_id] = row
            by_incident[normalized] = row
            continue
        same_labels = (
            _normalise_incident(existing.get("incident", "")) == normalized
            and
            existing.get("category") == row.get("category")
            and set(existing.get("expected_supported", [])) == set(row.get("expected_supported", []))
            and set(existing.get("expected_uncertain", [])) == set(row.get("expected_uncertain", []))
        )
        if not same_labels:
            raise ValueError(f"Conflicting duplicate incident/ID cannot be auto-deduplicated: {case_id}")
        duplicates.append({"duplicate_id": case_id, "kept_id": str(existing.get("id", "")), "reason": "same normalized incident and labels"})
    return unique, duplicates


def stratified_split(records: list[dict[str, Any]], test_fraction: float = 0.2, seed: int = 2026):
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between 0 and 1")
    errors = validate_dataset(records, require_reviewed=True)
    if errors:
        raise ValueError("Refusing to split unvalidated/unreviewed cases: " + "; ".join(errors))
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in records:
        groups[row["category"]].append(row)
    too_small = sorted(category for category, group in groups.items() if len(group) < 2)
    if too_small:
        raise ValueError("Stratified split requires at least two reviewed cases per category: " + ", ".join(too_small))
    rng = random.Random(seed)
    train, test = [], []
    for category in sorted(groups):
        group = list(groups[category])
        rng.shuffle(group)
        test_count = max(1, min(len(group) - 1, round(len(group) * test_fraction)))
        test.extend(group[:test_count])
        train.extend(group[test_count:])
    return train, test


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate reviewed benchmark data and create reproducible stratified splits.")
    parser.add_argument("--input", type=Path, default=ROOT / "ground_truth.json")
    parser.add_argument("--split-output", type=Path)
    parser.add_argument("--deduplicate-output", type=Path, help="Write exact duplicate-cleaned data plus a duplicate audit JSON.")
    parser.add_argument("--test-fraction", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()
    rows = json.loads(args.input.read_text(encoding="utf-8"))
    if args.deduplicate_output:
        rows, duplicate_report = deduplicate_dataset(rows)
        args.deduplicate_output.parent.mkdir(parents=True, exist_ok=True)
        args.deduplicate_output.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
        args.deduplicate_output.with_suffix(".duplicates.json").write_text(json.dumps(duplicate_report, indent=2), encoding="utf-8")
        print(f"Deduplicated to {len(rows)} records; audited {len(duplicate_report)} exact duplicates.")
    errors = validate_dataset(rows, require_reviewed=bool(args.split_output))
    if errors:
        raise SystemExit("Dataset validation failed:\n- " + "\n- ".join(errors))
    print(f"Validated {len(rows)} records; no labels were generated.")
    if args.split_output:
        train, test = stratified_split(rows, args.test_fraction, args.seed)
        args.split_output.mkdir(parents=True, exist_ok=True)
        (args.split_output / "train.json").write_text(json.dumps(train, indent=2), encoding="utf-8")
        (args.split_output / "test.json").write_text(json.dumps(test, indent=2), encoding="utf-8")
        print(f"Wrote {len(train)} train and {len(test)} test reviewed cases to {args.split_output}")


if __name__ == "__main__":
    main()
