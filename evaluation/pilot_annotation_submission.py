"""Fail-closed validation for independent pilot annotation submissions.

This utility never edits or merges source submissions and never creates labels.
It validates supplied JSONL against the existing schema, packet identity, and a
reviewer-approved section registry supplied explicitly by the operator.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import jsonschema

EXPECTED_IDS = ["PILOT-001", "PILOT-002", "PILOT-003", "PILOT-004",
                "PILOT-006", "PILOT-008", "PILOT-010", "PILOT-011"]
EXPECTED_PACKET_SHA256 = "d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_no, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not raw.strip():
            continue
        value = json.loads(raw)
        if not isinstance(value, dict):
            raise ValueError(f"{path}:{line_no}: record must be a JSON object")
        rows.append(value)
    return rows


def validate_submission(path: Path, schema_path: Path, *, reference_sections: set[str] | None,
                        reference_approved: bool, expected_packet_sha256: str = EXPECTED_PACKET_SHA256
                        ) -> dict[str, Any]:
    raw_digest = sha256(path)
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())
    errors: list[str] = []
    try:
        rows = read_jsonl(path)
    except (ValueError, json.JSONDecodeError) as exc:
        return {"path": str(path), "sha256": raw_digest, "valid": False, "errors": [str(exc)]}
    ids = [str(row.get("case_id", "")) for row in rows]
    if ids != EXPECTED_IDS:
        errors.append("case IDs/order do not match the frozen v2 packet")
    if len(set(ids)) != len(ids):
        errors.append("duplicate case_id")
    annotator_codes: set[str] = set()
    for index, row in enumerate(rows, 1):
        for error in validator.iter_errors(row):
            errors.append(f"record {index}: {'.'.join(map(str, error.absolute_path))}: {error.message}")
        if row.get("record_type") != "independent_annotation":
            errors.append(f"record {index}: expected independent_annotation")
        if row.get("packet_version") != "v2" or row.get("packet_sha256", "").lower() != expected_packet_sha256:
            errors.append(f"record {index}: packet version/hash mismatch")
        code = row.get("annotator_code")
        if isinstance(code, str):
            annotator_codes.add(code)
        if row.get("annotation_state") == "SUBMITTED" and not reference_approved:
            errors.append(f"record {index}: approved statutory reference unavailable; submission cannot be accepted")
        for provision in row.get("proposed_provisions", []):
            section = str(provision.get("section_number", ""))
            if reference_sections is None:
                errors.append(f"record {index}: no section registry supplied for membership check")
            elif section not in reference_sections:
                errors.append(f"record {index}: section {section} absent from supplied reference registry")
    if len(annotator_codes) > 1:
        errors.append("annotator_code must be consistent within one submission file")
    return {"path": str(path), "sha256": raw_digest, "record_count": len(rows),
            "case_ids": ids, "annotator_codes": sorted(annotator_codes),
            "source_preserved": True, "valid": not errors, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submission", nargs=2, type=Path, metavar="SUBMISSION")
    parser.add_argument("--schema", type=Path, default=Path("research/PILOT_ANNOTATION_SCHEMA.json"))
    parser.add_argument("--reference-json", type=Path,
                        help="JSON object with approved=true and section_numbers list; no implicit corpus is trusted")
    parser.add_argument("--output", required=True, type=Path, help="Validation report output; inputs are read only")
    args = parser.parse_args()
    approved, sections = False, None
    if args.reference_json:
        reference = json.loads(args.reference_json.read_text(encoding="utf-8"))
        approved = reference.get("approved") is True
        sections = {str(v) for v in reference.get("section_numbers", [])}
    results = [validate_submission(path, args.schema, reference_sections=sections,
                                   reference_approved=approved) for path in args.submission]
    distinct_codes = [set(item["annotator_codes"]) for item in results]
    report = {"status": "VALID" if all(item["valid"] for item in results) and
              len(distinct_codes) == 2 and distinct_codes[0].isdisjoint(distinct_codes[1]) else "INVALID",
              "reference_approved": approved, "reference_registry_supplied": sections is not None,
              "submissions": results,
              "independent_codes_distinct": len(distinct_codes) == 2 and distinct_codes[0].isdisjoint(distinct_codes[1]),
              "gold_labels_created": False, "submissions_modified": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "output": str(args.output),
                      "gold_labels_created": False, "submissions_modified": False}, indent=2))
    return 0 if report["status"] == "VALID" else 1


if __name__ == "__main__":
    raise SystemExit(main())
