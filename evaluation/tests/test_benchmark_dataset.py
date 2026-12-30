import json
import unittest
from pathlib import Path

from evaluation.benchmark_dataset import validate_records, validate_split_files
from evaluation.run_research_experiment import _reject_locked_test_cases


class BenchmarkDatasetTests(unittest.TestCase):
    def setUp(self):
        self.template = json.loads(Path("evaluation/datasets/template.jsonl").read_text(encoding="utf-8"))

    def test_empty_label_template_is_valid_without_inventing_gold(self):
        self.assertEqual(validate_records([self.template]), [])
        self.assertEqual(self.template["gold_bns_sections"], [])

    def test_rejects_noncanonical_section_and_unadjudicated_label(self):
        record = dict(self.template)
        record["gold_bns_sections"] = [{"section_number": "999", "section_title": "unverified"}]
        errors = validate_records([record])
        self.assertTrue(any("absent from local canonical dataset" in error for error in errors))
        self.assertTrue(any("only after adjudication" in error for error in errors))

    def test_rejects_duplicate_case_ids_and_normalized_narratives(self):
        first = dict(self.template, case_id="A", complaint_narrative="Same complaint text")
        second = dict(self.template, case_id="A", complaint_narrative=" same   complaint TEXT ")
        errors = validate_records([first, second])
        self.assertTrue(any("duplicate case_id" in error for error in errors))
        self.assertTrue(any("duplicate normalized narrative" in error for error in errors))

    def test_adjudicated_record_requires_two_independent_reviewers_and_rationale(self):
        record = dict(self.template, annotation_status="adjudicated", adjudication_status="adjudicated")
        errors = validate_records([record], require_adjudicated=True)
        self.assertTrue(any("two distinct annotators" in error for error in errors))
        self.assertTrue(any("adjudication_rationale" in error for error in errors))

    def test_e1_to_e4_configs_share_isolated_corpus_and_cutoff(self):
        configs = [json.loads(Path(f"evaluation/configs/e{i}_{name}.json").read_text(encoding="utf-8"))
                   for i, name in [(1, "bm25"), (2, "dense"), (3, "multiquery_rrf"), (4, "hybrid_rrf")]]
        self.assertEqual({c["chroma_db_path"] for c in configs}, {"evaluation/data/chroma_lawaid_research_nomic_v1"})
        self.assertEqual({c["chroma_collection"] for c in configs}, {"lawaid_research_nomic_v1"})
        self.assertEqual({c["top_k"] for c in configs}, {20})
        self.assertTrue(all(c["generation_enabled"] is False for c in configs))

    def test_flags_near_duplicate_narratives(self):
        base = "A person entered the complainant's shop at night and took a locked metal cash box without permission."
        first = dict(self.template, case_id="A", complaint_narrative=base)
        second = dict(self.template, case_id="B", complaint_narrative=base.replace("locked metal", "locked metallic"))
        errors = validate_records([first, second])
        self.assertTrue(any("near-duplicate" in error for error in errors))

    def test_rejects_source_family_split_leakage(self):
        first = dict(self.template, case_id="A", source_id="SRC-1", case_family_id="FAM-1", split="development")
        second = dict(self.template, case_id="B", source_id="SRC-1", case_family_id="FAM-1", split="locked_test")
        errors = validate_records([first, second])
        self.assertTrue(any("case family" in error and "leaks" in error for error in errors))
        self.assertTrue(any("source_id" in error and "leaks" in error for error in errors))

    def test_rejects_missing_source_provenance_for_annotated_case(self):
        record = dict(self.template, annotation_status="independent_review", source_id="", source_provenance="")
        errors = validate_records([record])
        self.assertTrue(any("requires source_id" in error for error in errors))
        self.assertTrue(any("complete source provenance" in error for error in errors))

    def test_independent_review_status_requires_two_blinded_submissions(self):
        record = dict(self.template, annotation_status="independent_review", source_id="SRC-1",
                      source_provenance="Traceable public source", annotator_ids=["A1"],
                      annotator_reviews=[{"annotator_id": "A1", "proposed_sections": [], "rationale": "reviewed",
                                          "reviewed_at": "2026-01-01", "blinded_to_models": True}])
        errors = validate_records([record])
        self.assertTrue(any("two distinct annotator submissions" in error for error in errors))

    def test_rejects_model_origin_for_final_gold(self):
        record = dict(self.template, annotation_status="adjudicated", adjudication_status="adjudicated",
                      source_id="SRC", source_provenance="traceable source", annotator_ids=["x", "y"],
                      annotator_reviews=[{"annotator_id": "x", "proposed_sections": ["303"], "rationale": "facts", "reviewed_at": "2026-01-01", "blinded_to_models": True},
                                         {"annotator_id": "y", "proposed_sections": ["303"], "rationale": "facts", "reviewed_at": "2026-01-01", "blinded_to_models": True}],
                      gold_bns_sections=[{"section_number": "303", "section_title": "Theft"}],
                      adjudication_rationale="Confirmed by human adjudicator", label_origin="pending")
        errors = validate_records([record])
        self.assertTrue(any("human_adjudication" in error for error in errors))

    def test_empty_split_files_have_no_cross_split_leakage(self):
        self.assertEqual(validate_split_files([Path("evaluation/datasets/development.jsonl"),
                                               Path("evaluation/datasets/locked_test.jsonl")]), [])

    def test_experiment_runner_rejects_locked_test_partition(self):
        with self.assertRaisesRegex(RuntimeError, "LOCKED_TEST_BLOCKED"):
            _reject_locked_test_cases([{"case_id": "T-1", "split": "locked_test"}])


if __name__ == "__main__":
    unittest.main()
