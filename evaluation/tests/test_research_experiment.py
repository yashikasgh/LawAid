import json
import unittest
from pathlib import Path

from evaluation.run_research_experiment import _bm25


class ResearchExperimentTests(unittest.TestCase):
    def test_bm25_orders_matching_document_and_uses_metadata_section(self):
        corpus = [("d1", {"section": "11", "title": "hurt"}, "causing bodily injury by assault"),
                  ("d2", {"section": "12", "title": "theft"}, "dishonest taking movable property")]
        ranked = _bm25("bodily injury assault", corpus, 2)
        self.assertEqual(ranked[0]["section"], "11")
        self.assertEqual(ranked[0]["retrieval_method"], "research_bm25")

    def test_configs_are_valid_json_and_disable_generation(self):
        for path in Path("evaluation/configs").glob("*.json"):
            config = json.loads(path.read_text(encoding="utf-8-sig"))
            self.assertFalse(config["generation_enabled"], path.name)

if __name__ == "__main__":
    unittest.main()
