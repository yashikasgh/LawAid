import unittest

from evaluation.annotation_comparison import compare_submissions


class AnnotationComparisonTests(unittest.TestCase):
    def test_detects_disagreement_and_preserves_both_original_submissions(self):
        a1 = {"case_id": "PILOT-001", "applicable_provisions": [{"section_identifier": "303", "legal_reasoning": "reviewer one"}],
              "uncertainty_notes": "unclear intent", "insufficient_information": False}
        a2 = {"case_id": "PILOT-001", "applicable_provisions": [{"section_identifier": "304", "legal_reasoning": "reviewer two"}],
              "uncertainty_notes": "sequence unclear", "insufficient_information": False}
        before_1, before_2 = dict(a1), dict(a2)
        result = compare_submissions([a1], [a2])[0]
        self.assertEqual(result["comparison_status"], "disagreement")
        self.assertTrue(result["section_disagreement"])
        self.assertEqual(result["annotator_1_submission"], before_1)
        self.assertEqual(result["annotator_2_submission"], before_2)
        self.assertEqual(a1, before_1)
        self.assertEqual(a2, before_2)
        self.assertNotIn("gold_sections", result)
        self.assertNotIn("adjudicated_sections", result)

    def test_agreement_still_requires_human_confirmation(self):
        row = {"case_id": "PILOT-002", "applicable_provisions": [], "uncertainty_notes": "", "insufficient_information": True}
        result = compare_submissions([row], [row])[0]
        self.assertEqual(result["comparison_status"], "agreement_pending_human_confirmation")
        self.assertFalse(result["human_adjudication_required"])
        self.assertNotIn("gold_sections", result)

    def test_missing_submission_is_reported_without_filling_it(self):
        row = {"case_id": "PILOT-003", "applicable_provisions": None}
        result = compare_submissions([row], [])[0]
        self.assertEqual(result["comparison_status"], "missing_submission")
        self.assertIsNone(result["annotator_2_submission"])
        self.assertTrue(result["human_adjudication_required"])


if __name__ == "__main__":
    unittest.main()
