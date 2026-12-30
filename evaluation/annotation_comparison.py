"""Compare two blinded submissions without adjudicating or creating gold labels."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
from typing import Any


def _proposed_sections(record: dict[str, Any]) -> tuple[str, ...]:
    values = record.get("applicable_provisions")
    if not isinstance(values, list):
        return ()
    sections = []
    for item in values:
        if isinstance(item, dict):
            section = item.get("section_identifier")
            if section is not None and str(section).strip():
                sections.append(str(section).strip())
    return tuple(sorted(set(sections)))


def _submission_complete(record: dict[str, Any]) -> bool:
    provisions = record.get("applicable_provisions")
    provisions_complete = isinstance(provisions, list) and all(
        isinstance(item, dict)
        and bool(str(item.get("section_identifier", "")).strip())
        and bool(str(item.get("section_title", "")).strip())
        and isinstance(item.get("supporting_facts"), list)
        and bool(item.get("supporting_facts"))
        and bool(str(item.get("legal_reasoning", "")).strip())
        for item in provisions
    )
    return (
        isinstance(record.get("missing_information_notes"), str)
        and provisions_complete
        and isinstance(record.get("uncertainty_notes"), str)
        and isinstance(record.get("insufficient_information"), bool)
        and isinstance(record.get("alternative_interpretations"), list)
    )


def _submission_started(record: dict[str, Any]) -> bool:
    return any(record.get(field) is not None for field in (
        "missing_information_notes", "applicable_provisions", "uncertainty_notes",
        "insufficient_information", "alternative_interpretations",
    ))


def compare_submissions(annotator_1: list[dict[str, Any]],
                        annotator_2: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return pairwise differences and verbatim copies of both originals.

    The result intentionally has no final-label field and cannot resolve a
    disagreement. A human adjudicator must make and record that decision.
    """
    first_by_id = {str(row["case_id"]): row for row in annotator_1}
    second_by_id = {str(row["case_id"]): row for row in annotator_2}
    if len(first_by_id) != len(annotator_1) or len(second_by_id) != len(annotator_2):
        raise ValueError("duplicate case_id in annotation submission")
    results = []
    for case_id in sorted(set(first_by_id) | set(second_by_id)):
        first = first_by_id.get(case_id)
        second = second_by_id.get(case_id)
        if first is None or second is None:
            results.append({
                "case_id": case_id,
                "comparison_status": "missing_submission",
                "annotator_1_submission": copy.deepcopy(first),
                "annotator_2_submission": copy.deepcopy(second),
                "section_disagreement": None,
                "field_differences": ["submission_missing"],
                "human_adjudication_required": True,
            })
            continue
        first_complete = _submission_complete(first)
        second_complete = _submission_complete(second)
        if not first_complete or not second_complete:
            results.append({
                "case_id": case_id,
                "comparison_status": "unsubmitted" if not _submission_started(first) and not _submission_started(second) else "submission_incomplete",
                "annotator_1_submission": copy.deepcopy(first),
                "annotator_2_submission": copy.deepcopy(second),
                "section_disagreement": None,
                "field_differences": ["submission_not_complete"],
                "human_adjudication_required": True,
            })
            continue
        fields = ["missing_information_notes", "uncertainty_notes", "insufficient_information", "alternative_interpretations"]
        differences = [field for field in fields if first.get(field) != second.get(field)]
        section_disagreement = _proposed_sections(first) != _proposed_sections(second)
        if section_disagreement:
            differences.insert(0, "applicable_provisions")
        elif first.get("applicable_provisions") != second.get("applicable_provisions"):
            differences.insert(0, "provision_details")
        results.append({
            "case_id": case_id,
            "comparison_status": "disagreement" if differences else "agreement_pending_human_confirmation",
            "annotator_1_submission": copy.deepcopy(first),
            "annotator_2_submission": copy.deepcopy(second),
            "section_disagreement": section_disagreement,
            "field_differences": differences,
            "human_adjudication_required": bool(differences),
        })
    return results


def _load(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict) or not row.get("case_id"):
            raise ValueError(f"{path}:{line_no}: each row must be an object with case_id")
        rows.append(row)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare blinded annotation files; never finalizes BNS labels.")
    parser.add_argument("annotator_1", type=Path)
    parser.add_argument("annotator_2", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        results = compare_submissions(_load(args.annotator_1), _load(args.annotator_2))
    except (ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "invalid", "error": str(exc)}, indent=2))
        return 1
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in results), encoding="utf-8")
    print(json.dumps({"status": "compared_no_adjudication", "case_count": len(results),
                      "disagreement_count": sum(row["comparison_status"] == "disagreement" for row in results),
                      "unsubmitted_count": sum(row["comparison_status"] in {"unsubmitted", "submission_incomplete"} for row in results),
                      "missing_submission_count": sum(row["comparison_status"] == "missing_submission" for row in results),
                      "output": str(args.output)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
