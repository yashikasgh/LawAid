import pytest
import json
from pathlib import Path

from evaluation.dataset_tools import deduplicate_dataset, stratified_split, validate_dataset


def reviewed(case_id, category, supported):
    labels = [supported]
    return {
        "id": case_id, "category": category, "incident": f"Incident {case_id}",
        "expected_supported": labels, "expected_uncertain": [],
        "annotator_1": "A", "annotator_1_supported": labels,
        "annotator_1_uncertain": [], "annotator_2": "B",
        "annotator_2_supported": labels, "annotator_2_uncertain": [],
        "reviewer": "R", "review_status": "approved",
        "adjudicated_supported": labels, "adjudicated_uncertain": [],
        "adjudication_note": "Independent labels agreed.", "review_date": "2026-01-10",
        "source_scenario_id": "",
    }


def test_validation_reports_duplicate_ids_and_normalized_incidents():
    rows = [reviewed("A", "theft", "303"), reviewed("A", "theft", "303")]
    rows[1]["incident"] = "  INCIDENT   A "
    errors = validate_dataset(rows)
    assert any("duplicate id" in item for item in errors)
    assert any("duplicate normalized incident" in item for item in errors)


def test_deduplicate_keeps_one_exact_case_and_audits_duplicate():
    row = reviewed("A", "theft", "303")
    duplicate = {**row, "id": "A-copy", "incident": "  INCIDENT   A "}
    unique, audit = deduplicate_dataset([row, duplicate])
    assert len(unique) == 1
    assert audit == [{"duplicate_id": "A-copy", "kept_id": "A", "reason": "same normalized incident and labels"}]


def test_deduplicate_refuses_conflicting_labels():
    row = reviewed("A", "theft", "303")
    duplicate = {**row, "id": "A-copy", "expected_supported": ["304"]}
    with pytest.raises(ValueError, match="Conflicting duplicate"):
        deduplicate_dataset([row, duplicate])


def test_split_requires_reviewed_and_is_reproducible_and_stratified():
    rows = [reviewed("A1", "theft", "303"), reviewed("A2", "theft", "303"),
            reviewed("B1", "hurt", "115"), reviewed("B2", "hurt", "115")]
    train, test = stratified_split(rows, test_fraction=0.5, seed=19)
    train2, test2 = stratified_split(rows, test_fraction=0.5, seed=19)
    assert [row["id"] for row in train] == [row["id"] for row in train2]
    assert [row["id"] for row in test] == [row["id"] for row in test2]
    assert {row["category"] for row in test} == {"theft", "hurt"}


def test_current_pilot_cannot_be_split_without_annotation_metadata():
    pilot = json.loads((Path(__file__).parents[1] / "ground_truth.json").read_text(encoding="utf-8"))
    errors = validate_dataset(pilot, require_reviewed=True)
    assert any("missing review fields" in item for item in errors)
    with pytest.raises(ValueError, match="at least two"):
        stratified_split([reviewed("A", "theft", "303")])


def test_reviewed_cases_require_iso_review_date_and_adjudicated_labels():
    row = reviewed("A", "theft", "303")
    row["review_date"] = "10/01/2026"
    row["adjudicated_supported"] = ["304"]
    errors = validate_dataset([row], require_reviewed=True)
    assert any("review_date must use YYYY-MM-DD" in item for item in errors)
    assert any("do not match adjudicated labels" in item for item in errors)
