import unittest

from evaluation.retrieval_metrics import aggregate_retrieval, ndcg_at_k, percentile, recall_at_k, reciprocal_rank


class RetrievalMetricsTests(unittest.TestCase):
    def test_recall_mrr_ndcg(self):
        ranked = ["9", "2", "7"]
        gold = ["2", "7"]
        self.assertEqual(recall_at_k(ranked, gold, 1), 0.0)
        self.assertEqual(recall_at_k(ranked, gold, 2), 0.5)
        self.assertEqual(reciprocal_rank(ranked, gold), 0.5)
        self.assertGreater(ndcg_at_k(ranked, gold, 10), 0.0)

    def test_empty_gold_is_n_a_and_zero_rows_do_not_divide(self):
        self.assertIsNone(recall_at_k(["1"], [], 5))
        self.assertIsNone(reciprocal_rank([], []))
        self.assertEqual(aggregate_retrieval([])["n_scored"], 0)

    def test_aggregate_excludes_unavailable(self):
        rows = [{"retrieval_status": "measured", "gold_sections": ["1"], "recall_at_5": 1.0, "recall_at_10": 1.0, "recall_at_20": 1.0, "mrr": 1.0, "ndcg_at_10": 1.0},
                {"retrieval_status": "unavailable", "recall_at_5": None}]
        self.assertEqual(aggregate_retrieval(rows)["recall_at_5"], 1.0)
        self.assertEqual(percentile([1.0, 2.0, 3.0], .95), 3.0)

if __name__ == "__main__":
    unittest.main()
