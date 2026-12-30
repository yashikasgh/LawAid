import unittest

from ai.security.privacy_gateway import sanitize_text
from evaluation.run_privacy_evaluation import evaluate


class ResearchPrivacyTests(unittest.TestCase):
    def test_synthetic_identifiers_are_scrubbed_and_ordinary_numbers_survive(self):
        result = sanitize_text("Aadhaar 2345 6789 0123 PAN ABCDE1234F phone 9876543210 email sample@example.test", ner_mode="off")
        for raw in ("2345 6789 0123", "ABCDE1234F", "9876543210", "sample@example.test"):
            self.assertNotIn(raw, result["sanitized_text"])
        ordinary = sanitize_text("12 exhibits and 2024 records", ner_mode="off")
        self.assertEqual(ordinary["sanitized_text"], "12 exhibits and 2024 records")

    def test_hindi_digit_ocr_fixture(self):
        result = sanitize_text("मोबाइल ९८ ७६५ ४३२१०; पहचान २३४५ ६७८९ ०१२३", ner_mode="off")
        self.assertNotIn("९८ ७६५ ४३२१०", result["sanitized_text"])
        self.assertNotIn("२३४५ ६७८९ ०१२३", result["sanitized_text"])

    def test_report_has_only_synthetic_cases(self):
        result = evaluate()
        self.assertEqual(result["case_count"], 3)
        self.assertIn("synthetic", result["scope"])
        self.assertEqual(result["sensitive_entity_leakage_rate"], 0.0)

if __name__ == "__main__":
    unittest.main()
