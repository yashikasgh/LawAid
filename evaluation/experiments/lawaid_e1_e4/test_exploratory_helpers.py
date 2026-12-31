import unittest

from evaluation.experiments.lawaid_e1_e4.run_exploratory import (
    _compact_item, _records_digest, _section_view, _method_failure_rows,
)


class ExploratoryHelperTests(unittest.TestCase):
    def test_section_view_deduplicates_chunks_by_first_rank(self):
        rows = [
            {"id": "chunk-a", "section": "101", "title": "Title A", "rank": 1, "distance": 0.2},
            {"id": "chunk-b", "section": "101", "title": "Title A", "rank": 2, "distance": 0.3},
            {"id": "chunk-c", "section": "102", "title": "Title B", "rank": 3, "distance": 0.4},
        ]
        sections = _section_view(rows, 20)
        self.assertEqual([row["section_id"] for row in sections], ["101", "102"])
        self.assertEqual(sections[0]["document_id"], "chunk-a")
        self.assertEqual(sections[1]["rank"], 2)

    def test_compact_results_remove_full_document_text(self):
        item = {"id": "chunk-x", "section": "101", "text": "synthetic text",
                "target_clause_text": "synthetic text", "distance": 0.25}
        compact = _compact_item(item)
        self.assertNotIn("text", compact)
        self.assertNotIn("target_clause_text", compact)
        self.assertEqual(compact["section"], "101")

    def test_snapshot_digest_is_stable_and_order_sensitive(self):
        a = {"id": "a", "document": "synthetic", "metadata": {"section": "101"}, "embedding": [0.1]}
        b = {"id": "b", "document": "synthetic", "metadata": {"section": "102"}, "embedding": [0.2]}
        self.assertEqual(_records_digest([a, b]), _records_digest([a, b]))
        self.assertNotEqual(_records_digest([a, b]), _records_digest([b, a]))

    def test_failed_dense_method_has_no_legal_metrics_or_results(self):
        rows = _method_failure_rows("E2", "ollama_unavailable")
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(row["raw_top20"] == [] and row["section_top20"] == [] for row in rows))
        self.assertTrue(all(row["legal_accuracy_metrics"] == "N/A_NO_ADJUDICATED_GOLD" for row in rows))


if __name__ == "__main__":
    unittest.main()
