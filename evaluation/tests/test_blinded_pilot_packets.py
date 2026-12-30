import json
import re
import unittest
from pathlib import Path


ROOT = Path("evaluation/datasets")
PILOT = ROOT / "pilot_annotation"


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


class BlindedPilotPacketTests(unittest.TestCase):
    def test_packets_have_same_11_neutral_cases_and_only_allowed_fields(self):
        a1 = read_jsonl(PILOT / "annotator_1.jsonl")
        a2 = read_jsonl(PILOT / "annotator_2.jsonl")
        self.assertEqual(len(a1), 11)
        self.assertEqual(len(a2), 11)
        allowed = {"case_id", "complaint_narrative", "relevant_facts", "missing_information_notes",
                   "applicable_provisions", "uncertainty_notes", "insufficient_information", "alternative_interpretations"}
        self.assertEqual([row["case_id"] for row in a1], [row["case_id"] for row in a2])
        for left, right in zip(a1, a2):
            self.assertEqual(set(left), allowed)
            self.assertEqual(set(right), allowed)
            self.assertEqual(left["complaint_narrative"], right["complaint_narrative"])
            self.assertEqual(left["relevant_facts"], right["relevant_facts"])
            self.assertEqual(left["missing_information_notes"], None)
            self.assertEqual(left["applicable_provisions"], None)
            self.assertEqual(left["uncertainty_notes"], None)
            self.assertIsNone(left["insufficient_information"])
            self.assertIsNone(left["alternative_interpretations"])

    def test_source_details_and_held_cases_do_not_leak_to_packets(self):
        a1 = read_jsonl(PILOT / "annotator_1.jsonl")
        a2 = read_jsonl(PILOT / "annotator_2.jsonl")
        packet_text = json.dumps(a1 + a2, ensure_ascii=False)
        mapping = json.loads((PILOT / "internal_source_mapping.json").read_text(encoding="utf-8"))
        self.assertEqual(len(mapping["provisional_cases"]), 11)
        self.assertEqual(len(mapping["held_special_cases"]), 4)
        for entry in mapping["provisional_cases"] + mapping["held_special_cases"]:
            for field in ("source_url", "source_title", "court", "underlying_fir"):
                value = entry.get(field)
                if value:
                    self.assertNotIn(str(value), packet_text)
        held = read_jsonl(PILOT / "held_special_cases.jsonl")
        held_ids = {row["held_case_id"] for row in held}
        self.assertEqual(len(held_ids), 4)
        self.assertFalse(any(row["case_id"].startswith("HELD-") for row in a1 + a2))
        for entry in mapping["provisional_cases"] + mapping["held_special_cases"]:
            source_mentions = entry.get("source_section_mentions_non_gold")
            if source_mentions:
                self.assertNotIn(str(source_mentions), packet_text)
                section_tokens = set(re.findall(r"\b\d{1,3}(?:\([0-9A-Za-z]+\))?\b", str(source_mentions)))
                for token in section_tokens:
                    self.assertNotRegex(packet_text, rf"(?<!\w){re.escape(token)}(?!\w)")

    def test_candidate_labels_are_blank_and_no_split_is_assigned(self):
        candidates = read_jsonl(ROOT / "candidate_cases.jsonl")
        self.assertEqual(len(candidates), 11)
        for row in candidates:
            self.assertEqual(row["gold_bns_sections"], [])
            self.assertEqual(row["label_origin"], "pending")
            self.assertEqual(row["split"], "unassigned")
            self.assertEqual(row["annotation_status"], "unannotated")
        adjudication = read_jsonl(PILOT / "adjudication_template.jsonl")
        self.assertEqual(len(adjudication), 11)
        self.assertTrue(all(row["finalized_by_human"] is False and row["adjudicated_sections"] is None for row in adjudication))


if __name__ == "__main__":
    unittest.main()
