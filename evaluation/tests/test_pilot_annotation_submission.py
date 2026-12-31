import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from evaluation.pilot_annotation_submission import (
    EXPECTED_IDS, EXPECTED_PACKET_SHA256, validate_submission,
)

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "research/PILOT_ANNOTATION_SCHEMA.json"


def synthetic_submission(code: str, section: str = "12") -> list[dict]:
    rows = []
    for case_id in EXPECTED_IDS:
        rows.append({
            "record_type": "independent_annotation", "schema_version": "1.0",
            "case_id": case_id, "packet_version": "v2", "packet_sha256": EXPECTED_PACKET_SHA256,
            "annotator_code": code, "annotation_state": "SUBMITTED",
            "statutory_reference": {"status": "APPROVED", "citation": "SYNTHETIC ONLY",
                                     "edition_or_version": "SYNTHETIC TEST", "sha256": "a" * 64},
            "proposed_provisions": [{"section_number": section, "subsection": "", "provision_title": "synthetic",
                "classification": "SUPPORTED", "narrative_evidence": [{"exact_text": "synthetic fact", "locator": "test"}],
                "ingredient_reasoning": "synthetic test only", "missing_elements": [],
                "contradictory_or_limiting_facts": [], "confidence": "LOW", "reasoning": "synthetic test only", "condition": ""}],
            "provisions_not_determinable": [], "additional_facts_needed": [],
            "overall_insufficient_information": False, "overall_comments": "synthetic test only",
            "submitted_at": "2026-12-30T00:00:00Z",
        })
    return rows


class SubmissionValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "submission.jsonl"

    def write(self, rows):
        raw = "".join(json.dumps(row) + "\n" for row in rows).encode()
        self.path.write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def test_accepts_synthetic_submission_only_with_approved_supplied_reference(self):
        digest = self.write(synthetic_submission("ANON-TEST1"))
        report = validate_submission(self.path, SCHEMA, reference_sections={"12"}, reference_approved=True)
        self.assertTrue(report["valid"])
        self.assertEqual(report["sha256"], digest)
        self.assertTrue(report["source_preserved"])

    def test_fails_closed_when_reference_not_approved(self):
        self.write(synthetic_submission("ANON-TEST1"))
        report = validate_submission(self.path, SCHEMA, reference_sections={"12"}, reference_approved=False)
        self.assertFalse(report["valid"])
        self.assertTrue(any("approved statutory reference unavailable" in error for error in report["errors"]))

    def test_rejects_section_absent_from_supplied_reference(self):
        self.write(synthetic_submission("ANON-TEST1", "999"))
        report = validate_submission(self.path, SCHEMA, reference_sections={"12"}, reference_approved=True)
        self.assertFalse(report["valid"])
        self.assertTrue(any("absent from supplied reference" in error for error in report["errors"]))

    def test_rejects_missing_case_and_malformed_annotation(self):
        rows = synthetic_submission("ANON-TEST1")[:-1]
        rows[0]["proposed_provisions"][0]["classification"] = "GOLD"
        self.write(rows)
        report = validate_submission(self.path, SCHEMA, reference_sections={"12"}, reference_approved=True)
        self.assertFalse(report["valid"])
        self.assertTrue(any("case IDs/order" in error for error in report["errors"]))

    def test_source_submission_bytes_are_not_rewritten(self):
        original = self.write(synthetic_submission("ANON-TEST1"))
        validate_submission(self.path, SCHEMA, reference_sections={"12"}, reference_approved=True)
        self.assertEqual(hashlib.sha256(self.path.read_bytes()).hexdigest(), original)


if __name__ == "__main__":
    unittest.main()
