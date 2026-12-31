from __future__ import annotations

import hashlib

from evaluation.experiments.lawaid_e1_e4.run_step4c_section_top20 import (
    E1_FILE,
    normalize_section_candidates,
    section_counts_by_method,
)


def candidate_rows():
    # Duplicate sections retain their first/best-ranked document occurrence.
    for index in range(1, 22):
        yield {"section": str(index), "id": f"doc-{index}", "rank": index, "distance": index / 100}
        if index == 3:
            yield {"section": "3", "id": "doc-3-duplicate", "rank": 22, "distance": 0.99}


def test_generator_candidates_count_dedupe_order_and_top20():
    materialized, unique, top20 = normalize_section_candidates(candidate_rows(), limit=20)
    assert len(materialized) == 22
    assert len(unique) == 21
    assert len(top20) == 20
    assert [row["section"] for row in top20] == [str(i) for i in range(1, 21)]
    assert len({row["section"] for row in top20}) == 20
    assert next(row for row in unique if row["section"] == "3")["id"] == "doc-3"


def test_normal_list_input_matches_generator_input():
    source = list(candidate_rows())
    from_list = normalize_section_candidates(source, limit=20)
    from_generator = normalize_section_candidates((row for row in source), limit=20)
    assert from_list == from_generator


def test_empty_generator_returns_empty_counts_and_sections():
    materialized, unique, top20 = normalize_section_candidates((row for row in ()), limit=20)
    assert materialized == []
    assert unique == []
    assert top20 == []


def test_section_count_summary_materializes_generator_once():
    rows = [
        {"case_id": "PILOT-001", "method": "E1", "section_id": "1"},
        {"case_id": "PILOT-001", "method": "E1", "section_id": "2"},
        {"case_id": "PILOT-001", "method": "E2", "section_id": "2"},
        {"case_id": "PILOT-002", "method": "E1", "section_id": "3"},
    ]
    assert section_counts_by_method((row for row in rows), "PILOT-001", ("E1", "E2", "E3")) == [2, 1, 0]


def test_e1_artifact_hash_is_unchanged():
    expected = "caf69aadd779806709b2f93d8af3322edd90a4d30b4dd960b58df207aacf8686"
    assert hashlib.sha256(E1_FILE.read_bytes()).hexdigest() == expected
