import json
import re
import subprocess
import unittest
from pathlib import Path


ROOT = Path("evaluation/datasets")
PILOT = ROOT / "pilot_annotation"


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


class BlindedPilotPacketTests(unittest.TestCase):
    def test_packets_have_same_eight_neutral_cases_and_only_allowed_fields(self):
        a1 = read_jsonl(PILOT / "annotator_1.jsonl")
        a2 = read_jsonl(PILOT / "annotator_2.jsonl")
        self.assertEqual(len(a1), 8)
        self.assertEqual(len(a2), 8)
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
            for field in ("missing_information_notes", "applicable_provisions", "uncertainty_notes",
                          "insufficient_information", "alternative_interpretations"):
                self.assertIsNone(right[field])
        self.assertEqual({r["case_id"] for r in a1}, {"PILOT-001", "PILOT-002", "PILOT-003", "PILOT-004",
                                                        "PILOT-006", "PILOT-008", "PILOT-010", "PILOT-011"})

    def test_source_details_and_held_cases_do_not_leak_to_packets(self):
        a1 = read_jsonl(PILOT / "annotator_1.jsonl")
        a2 = read_jsonl(PILOT / "annotator_2.jsonl")
        packet_text = json.dumps(a1 + a2, ensure_ascii=False)
        mapping = json.loads((PILOT / "internal_source_mapping.json").read_text(encoding="utf-8"))
        self.assertEqual(len(mapping["records"]), 11)
        self.assertEqual(len(mapping["preexisting_held_special_cases"]), 4)
        self.assertEqual(len(mapping["provisional_pilot_ids"]), 8)
        self.assertEqual(len(mapping["deferred_pilot_ids"]), 3)
        for entry in mapping["records"]:
            self.assertTrue(entry["official_judgment_url"].startswith("https://"))
            self.assertTrue(entry["pdf_page_paragraph_locator"])
            self.assertTrue(entry["source_derived_facts"])
            self.assertTrue(entry["court"])
            self.assertFalse(entry["original_fir_separately_obtained"])
            for field in ("official_judgment_url", "source_title", "court", "fir_details", "proceeding_number"):
                value = entry.get(field)
                if value:
                    self.assertNotIn(str(value), packet_text)
        held = read_jsonl(PILOT / "held_special_cases.jsonl")
        held_ids = {row["held_case_id"] for row in held}
        self.assertEqual(len(held_ids), 4)
        self.assertFalse(any(row["case_id"].startswith("HELD-") for row in a1 + a2))
        for entry in mapping["records"]:
            source_mentions = entry.get("source_reported_bns_sections_not_gold")
            if source_mentions:
                self.assertNotIn(str(source_mentions), packet_text)
                section_tokens = set(re.findall(r"\b\d{1,3}(?:\([0-9A-Za-z]+\))?\b", str(source_mentions)))
                for token in section_tokens:
                    self.assertNotRegex(packet_text, rf"(?<!\w){re.escape(token)}(?!\w)")
        mapping_by_id = {row["pilot_case_id"]: row for row in mapping["records"]}
        for packet in (a1, a2):
            for row in packet:
                internal = mapping_by_id[row["case_id"]]
                self.assertEqual(row["complaint_narrative"], internal["approved_for_blinded_packet_narrative"])
                self.assertEqual(row["relevant_facts"], internal["approved_for_blinded_packet_relevant_facts"])
        for row in a1 + a2:
            self.assertFalse(any(key in row for key in ("case_caption", "court", "fir_number", "source_url", "source_sections", "predictions")))
            self.assertNotRegex(row["case_id"], r"LAW-\d+")
            self.assertNotIn("LAW-", json.dumps(row, ensure_ascii=False))
            self.assertNotIn("BNS", json.dumps(row, ensure_ascii=False))

    def test_post_report_and_judicial_context_stays_restricted(self):
        packet = {row["case_id"]: row for row in read_jsonl(PILOT / "annotator_1.jsonl")}
        mapping = json.loads((PILOT / "internal_source_mapping.json").read_text(encoding="utf-8"))
        source = {row["pilot_case_id"]: row for row in mapping["records"]}
        self.assertIn("₹11 lakh", packet["PILOT-002"]["complaint_narrative"])
        self.assertNotIn("CCTV", packet["PILOT-003"]["complaint_narrative"])
        self.assertIn("CCTV", json.dumps(source["PILOT-003"].get("restricted_source_context")))
        self.assertNotIn("medical records", packet["PILOT-004"]["complaint_narrative"].lower())
        self.assertNotIn("cross-fir", packet["PILOT-004"]["complaint_narrative"].lower())
        self.assertIn("cross-FIR", source["PILOT-004"]["cross_fir_context"])
        for phrase in ("fingerprints", "crime-team", "iron rod", "CCTV"):
            self.assertNotIn(phrase.lower(), packet["PILOT-006"]["complaint_narrative"].lower())
        self.assertIn("fingerprints", json.dumps(source["PILOT-006"]["post_report_event_timeline"]).lower())
        for phrase in ("compromised", "impersonation", "accountant"):
            self.assertNotIn(phrase.lower(), packet["PILOT-008"]["complaint_narrative"].lower())
        self.assertIn("compromised", source["PILOT-008"]["later_investigation_context"].lower())

    def test_ai_preliminary_file_stays_separate_and_unshared(self):
        ai_path = ROOT / "ai_preliminary_review" / "lawaid_ai_preliminary_annotation_8case_pilot.jsonl"
        self.assertTrue(ai_path.exists())
        packet_text = (PILOT / "annotator_1.jsonl").read_text(encoding="utf-8") + (PILOT / "annotator_2.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("ai_preliminary_bns_candidates_not_gold", packet_text)
        self.assertNotIn("supporting_reasoning", packet_text)
        ignored = subprocess.run(["git", "check-ignore", "-q", str(ai_path)], capture_output=True)
        tracked = subprocess.run(["git", "ls-files", "--error-unmatch", str(ai_path)], capture_output=True)
        self.assertEqual(ignored.returncode, 0)
        self.assertNotEqual(tracked.returncode, 0)

    def test_candidate_labels_are_blank_and_no_split_is_assigned(self):
        candidates = read_jsonl(ROOT / "candidate_cases.jsonl")
        self.assertEqual(len(candidates), 8)
        for row in candidates:
            self.assertEqual(row["gold_bns_sections"], [])
            self.assertEqual(row["label_origin"], "pending")
            self.assertEqual(row["split"], "unassigned")
            self.assertEqual(row["annotation_status"], "unannotated")
            self.assertIsNone(row["insufficient_information"])
        adjudication = read_jsonl(PILOT / "adjudication_template.jsonl")
        self.assertEqual(len(adjudication), 8)
        self.assertTrue(all(row["finalized_by_human"] is False and row["adjudicated_sections"] is None for row in adjudication))

    def test_three_named_cases_remain_separate_and_deferred(self):
        deferred = read_jsonl(PILOT / "deferred_cases.jsonl")
        self.assertEqual({row["pilot_case_id"] for row in deferred}, {"PILOT-005", "PILOT-007", "PILOT-009"})
        self.assertEqual(len(deferred), 3)
        self.assertTrue(all(row["official_judgment_url"].startswith("https://") for row in deferred))
        self.assertTrue(all(row["original_fir_separately_obtained"] is False for row in deferred))
        packet_ids = {row["case_id"] for row in read_jsonl(PILOT / "annotator_1.jsonl")}
        self.assertFalse(packet_ids & {"PILOT-005", "PILOT-007", "PILOT-009"})

    def test_both_review_files_are_separate_and_no_automatic_adjudication_exists(self):
        first = PILOT / "annotator_1.jsonl"
        second = PILOT / "annotator_2.jsonl"
        self.assertNotEqual(first.resolve(), second.resolve())
        self.assertNotEqual(first.stat().st_size, 0)
        self.assertNotEqual(second.stat().st_size, 0)
        for path in (first, second):
            self.assertEqual(len(read_jsonl(path)), 8)
        adjudication = read_jsonl(PILOT / "adjudication_template.jsonl")
        self.assertTrue(all(row["finalized_by_human"] is False for row in adjudication))
        self.assertTrue(all(row["adjudicated_sections"] is None for row in adjudication))


if __name__ == "__main__":
    unittest.main()
