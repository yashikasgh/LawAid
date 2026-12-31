import unittest

from evaluation.experiments.lawaid_e1_e4.preflight import REQUIRED_APPROVALS, check_manifest


def approved_synthetic_manifest():
    return {
        "approvals": {name: {"status": "APPROVED", "evidence_reference": "SYNTHETIC-TEST"}
                      for name in REQUIRED_APPROVALS},
        "approved_corpus_sha256": "a" * 64,
        "adjudicated_dataset_sha256": "b" * 64,
        "frozen_query_sha256": "c" * 64,
        "frozen_config_sha256": "d" * 64,
        "experiment_collection": {"status": "NEW_ISOLATED_APPROVED_COLLECTION",
                                  "path": "evaluation/data/chroma_lawaid_experiment_v2"},
        "production_or_existing_research_collection_modified": False,
    }


class ExperimentPreflightTests(unittest.TestCase):
    def test_synthetic_fully_approved_manifest_passes(self):
        self.assertEqual(check_manifest(approved_synthetic_manifest()), [])

    def test_current_like_pending_manifest_fails_closed(self):
        manifest = {"approvals": {}, "experiment_collection": {"status": "not_created"}}
        blockers = check_manifest(manifest)
        self.assertGreaterEqual(len(blockers), len(REQUIRED_APPROVALS))
        self.assertTrue(any("approved_corpus_sha256" in item for item in blockers))

    def test_missing_evidence_does_not_pass_approval(self):
        manifest = approved_synthetic_manifest()
        manifest["approvals"]["statutory_corpus"]["evidence_reference"] = ""
        self.assertTrue(any("statutory_corpus" in item for item in check_manifest(manifest)))

    def test_modified_existing_collection_is_blocked(self):
        manifest = approved_synthetic_manifest()
        manifest["production_or_existing_research_collection_modified"] = True
        self.assertTrue(any("modified must be false" in item for item in check_manifest(manifest)))

    def test_existing_production_or_research_path_is_blocked(self):
        manifest = approved_synthetic_manifest()
        manifest["experiment_collection"]["path"] = "evaluation/data/chroma_lawaid_research_nomic_v1"
        self.assertTrue(any("existing research paths are prohibited" in item
                            for item in check_manifest(manifest)))


if __name__ == "__main__":
    unittest.main()
