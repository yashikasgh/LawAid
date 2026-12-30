import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "evaluation/datasets/pilot_annotation"
V1 = [PILOT / "annotator_1.jsonl", PILOT / "annotator_2.jsonl"]
V2 = [PILOT / "annotator_1_v2.jsonl", PILOT / "annotator_2_v2.jsonl"]
EXPECTED_IDS = [
    "PILOT-001", "PILOT-002", "PILOT-003", "PILOT-004",
    "PILOT-006", "PILOT-008", "PILOT-010", "PILOT-011",
]
V1_SHA256 = "45a045f17957d8fe55da43a3ae155ab82d3f7caf82155350bb6424467940bf7f"


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


class Step3HPacketTests(unittest.TestCase):
    def test_v1_packets_and_protected_backups_are_byte_identical_to_original_hash(self):
        backup_dir = PILOT / "backups/step3h_20261230T150700Z"
        for index, path in enumerate(V1, 1):
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            backup = backup_dir / f"step3h_v1_annotator_{index}.jsonl.bak"
            self.assertEqual(digest, V1_SHA256)
            self.assertEqual(backup.read_bytes(), path.read_bytes())

    def test_v2_packet_ids_content_and_blanks_match(self):
        first, second = [read_jsonl(path) for path in V2]
        self.assertEqual([row["case_id"] for row in first], EXPECTED_IDS)
        self.assertEqual([row["case_id"] for row in second], EXPECTED_IDS)
        self.assertEqual(first, second)
        for row in first:
            self.assertIsNone(row["missing_information_notes"])
            self.assertIsNone(row["applicable_provisions"])
            self.assertIsNone(row["uncertainty_notes"])
            self.assertIsNone(row["insufficient_information"])
            self.assertIsNone(row["alternative_interpretations"])

    def test_no_source_or_ai_fields_in_v2(self):
        forbidden = {"source", "source_url", "source_sections", "court", "fir_number",
                     "case_caption", "predictions", "ai_preliminary_bns_candidates_not_gold"}
        packet_text = "\n".join(path.read_text(encoding="utf-8-sig") for path in V2).casefold()
        for packet in V2:
            for row in read_jsonl(packet):
                self.assertFalse(forbidden.intersection(row))
                serialized = json.dumps(row, ensure_ascii=False).casefold()
                self.assertNotIn("http://", serialized)
                self.assertNotIn("https://", serialized)
                self.assertNotIn("bns", serialized)
                self.assertNotIn("src-", serialized)
                self.assertNotIn("law-", serialized)

        mapping = json.loads((PILOT / "internal_source_mapping.json").read_text(encoding="utf-8"))
        for entry in mapping["records"]:
            reported = entry.get("source_reported_bns_sections_not_gold")
            if reported:
                self.assertNotIn(str(reported).casefold(), packet_text)

    def test_required_case_transformations_and_material_facts(self):
        rows = {row["case_id"]: row for row in read_jsonl(V2[0])}
        self.assertIn("while travelling", rows["PILOT-001"]["complaint_narrative"])
        self.assertNotIn("returning home from work", rows["PILOT-001"]["complaint_narrative"])

        p2 = rows["PILOT-002"]["complaint_narrative"]
        self.assertIn("outside India", p2)
        self.assertIn("accompanying person", p2)
        self.assertNotIn("relative", p2)
        self.assertIn("₹11 lakh", p2)
        self.assertIn("motorcycle", p2)
        self.assertIn("snatched", p2)
        self.assertNotIn("towards his car", p2)
        self.assertNotIn("towards his car", json.dumps(rows["PILOT-002"]["relevant_facts"], ensure_ascii=False))

        p3 = rows["PILOT-003"]["complaint_narrative"]
        self.assertIn("two people arguing", p3)
        self.assertIn("intervene", p3)
        self.assertIn("fired", p3)
        self.assertIn("abdomen", p3)
        self.assertNotIn("neighbours", p3)
        self.assertNotIn("returning home", p3)

        p4 = rows["PILOT-004"]["complaint_narrative"]
        self.assertIn("shared premises", p4)
        self.assertIn("brother", p4)
        self.assertIn("hammer", p4)
        self.assertIn("another location", p4)
        self.assertIn("Later", p4)

        p6 = rows["PILOT-006"]["complaint_narrative"]
        self.assertIn("shop owner", p6)
        self.assertIn("commercial premises", p6)
        self.assertIn("employee", p6)
        self.assertIn("entrance shutter", p6)
        self.assertIn("drawer", p6)
        self.assertIn("₹10 lakh", p6)
        self.assertNotIn("in the morning", p6)

        p8 = rows["PILOT-008"]["complaint_narrative"]
        self.assertIn("organisation's bank account", p8)
        self.assertIn("₹95 lakh", p8)
        self.assertIn("unknown persons", p8)
        self.assertIn("online complaint", p8)
        self.assertNotIn("director", p8)
        self.assertNotIn("compromised", p8)
        self.assertNotIn("impersonation", p8)

        p10 = rows["PILOT-010"]["complaint_narrative"]
        self.assertIn("person at the location", p10)
        self.assertIn("motorcycle", p10)
        self.assertIn("three people", p10)
        self.assertIn("sticks and bricks", p10)
        self.assertIn("head injury and later died", p10)
        self.assertNotIn("upper floor", p10)
        self.assertNotIn("short distance", p10)

    def test_pilot_011_unchanged_and_candidate_dataset_untouched(self):
        v1 = {row["case_id"]: row for row in read_jsonl(V1[0])}
        v2 = {row["case_id"]: row for row in read_jsonl(V2[0])}
        self.assertEqual(v2["PILOT-011"], v1["PILOT-011"])
        candidate = read_jsonl(ROOT / "evaluation/datasets/candidate_cases.jsonl")
        self.assertEqual(len(candidate), 8)
        self.assertTrue(all(not row["gold_bns_sections"] for row in candidate))
        self.assertTrue(all(row["split"] == "unassigned" for row in candidate))


if __name__ == "__main__":
    unittest.main()
