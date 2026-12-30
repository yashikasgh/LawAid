import unittest

from evaluation.annotation_comparison import compare_submissions


class AnnotationComparisonTests(unittest.TestCase):
    def test_detects_disagreement_and_preserves_both_original_submissions(self):
        a1 = {"case_id": "PILOT-001", "applicable_provisions": [{"section_identifier": "303", "section_title": "Title one", "supporting_facts": ["fact"], "legal_reasoning": "reviewer one"}],
              "missing_information_notes": "ownership facts", "uncertainty_notes": "unclear intent",
              "insufficient_information": False, "alternative_interpretations": []}
        a2 = {"case_id": "PILOT-001", "applicable_provisions": [{"section_identifier": "304", "section_title": "Title two", "supporting_facts": ["fact"], "legal_reasoning": "reviewer two"}],
              "missing_information_notes": "sequence facts", "uncertainty_notes": "sequence unclear",
              "insufficient_information": False, "alternative_interpretations": []}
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
        row = {"case_id": "PILOT-002", "applicable_provisions": [], "missing_information_notes": "",
               "uncertainty_notes": "", "insufficient_information": True, "alternative_interpretations": []}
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

    def test_blank_packets_are_unsubmitted_not_agreement(self):
        row = {"case_id": "PILOT-004", "applicable_provisions": None, "missing_information_notes": None,
               "uncertainty_notes": None, "insufficient_information": None, "alternative_interpretations": None}
        result = compare_submissions([row], [row])[0]
        self.assertEqual(result["comparison_status"], "unsubmitted")
        self.assertTrue(result["human_adjudication_required"])

    def test_provision_without_supporting_facts_and_reasoning_is_incomplete(self):
        row = {"case_id": "PILOT-005", "missing_information_notes": "", "applicable_provisions": [
            {"section_identifier": "303", "section_title": "Theft", "supporting_facts": [], "legal_reasoning": ""}],
            "uncertainty_notes": "", "insufficient_information": False, "alternative_interpretations": []}
        result = compare_submissions([row], [row])[0]
        self.assertEqual(result["comparison_status"], "submission_incomplete")


if __name__ == "__main__":
    unittest.main()
