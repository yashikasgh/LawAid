import copy
import json
import unittest
from pathlib import Path

import jsonschema


ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "research/PILOT_ANNOTATION_SCHEMA.json"
TEMPLATE_PATH = ROOT / "research/PILOT_ANNOTATION_TEMPLATE_EXAMPLE.json"


class PilotAnnotationSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(cls.schema)
        cls.validator = jsonschema.Draft202012Validator(
            cls.schema, format_checker=jsonschema.FormatChecker()
        )

    def test_synthetic_blank_template_validates_without_labels(self):
        example = json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(self.validator.validate(example), None)
        self.assertEqual(example["record_type"], "synthetic_template")
        self.assertEqual(example["proposed_provisions"], [])
        self.assertIsNone(example["overall_insufficient_information"])
        self.assertEqual(example["statutory_reference"]["status"], "PENDING_APPROVAL")

    def test_template_rejects_nonblank_annotation_fields(self):
        example = json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))
        example["proposed_provisions"].append({"section_number": "123"})
        self.assertTrue(list(self.validator.iter_errors(example)))

    def test_submitted_annotation_requires_approved_statutory_reference(self):
        example = json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))
        submission = copy.deepcopy(example)
        submission.update({
            "record_type": "independent_annotation",
            "case_id": "PILOT-001",
            "packet_version": "v2",
            "annotator_code": "ANON-TEST",
            "annotation_state": "SUBMITTED",
            "proposed_provisions": [],
            "overall_insufficient_information": True,
            "submitted_at": "2026-12-30T15:00:00Z",
        })
        submission.pop("example_notice")
        self.assertTrue(list(self.validator.iter_errors(submission)))

    def test_unknown_or_adjudication_fields_cannot_be_added_to_independent_record(self):
        example = json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))
        submission = copy.deepcopy(example)
        submission.update({
            "record_type": "independent_annotation",
            "case_id": "PILOT-001",
            "packet_version": "v2",
            "annotator_code": "ANON-TEST",
        })
        submission.pop("example_notice")
        submission["adjudicated_sections"] = []
        self.assertTrue(list(self.validator.iter_errors(submission)))


if __name__ == "__main__":
    unittest.main()
