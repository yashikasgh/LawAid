import unittest
from evaluation.classification_metrics import multilabel_metrics, paired_bootstrap_ci
from evaluation.latency_metrics import summarize_latency


class ResearchMetricTests(unittest.TestCase):
    def test_multilabel_metrics_and_empty_set_exact_match(self):
        result = multilabel_metrics([["1", "2"], []], [["1"], []])
        self.assertEqual(result["micro_recall"], 0.5)
        self.assertEqual(result["exact_match_accuracy"], 0.5)

    def test_paired_bootstrap_is_reproducible_and_empty_safe(self):
        a = paired_bootstrap_ci([1, 0, 1], [0, 0, 1], seed=7, replicates=200)
        b = paired_bootstrap_ci([1, 0, 1], [0, 0, 1], seed=7, replicates=200)
        self.assertEqual(a, b)
        self.assertEqual(a["mean_difference"], 1 / 3)
        self.assertIsNone(paired_bootstrap_ci([], [])["mean_difference"])

    def test_latency_is_na_for_no_samples(self):
        self.assertIsNone(summarize_latency([])["p95_ms"])
        self.assertEqual(summarize_latency([1, 2, 3])["p50_ms"], 2)

if __name__ == "__main__":
    unittest.main()
