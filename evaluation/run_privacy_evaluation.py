from __future__ import annotations

import json
from pathlib import Path

from ai.security.privacy_gateway import sanitize_text
from evaluation.privacy_metrics import binary_entity_metrics

# Entirely synthetic format examples; they are not assigned to any person.
FIXTURES = [
    {"id": "synthetic-identifier-set", "text": "Aadhaar 2345 6789 0123 PAN ABCDE1234F phone 9876543210 email sample@example.test", "expected": ["aadhaar", "pan", "phone", "email"], "raw": ["2345 6789 0123", "ABCDE1234F", "9876543210", "sample@example.test"]},
    {"id": "synthetic-hindi-ocr", "text": "नाम अमन; मोबाइल ९८ ७६५ ४३२१०; पता २३४५ ६७८९ ०१२३", "expected": ["phone", "aadhaar"], "raw": ["९८ ७६५ ४३२१०", "२३४५ ६७८९ ०१२३"]},
    {"id": "synthetic-ordinary-number", "text": "There were 12 exhibits and 2024 records.", "expected": [], "raw": []},
]


def evaluate() -> dict:
    tp = fp = fn = leak_entities = expected_entities = 0
    case_rows = []
    for fixture in FIXTURES:
        result = sanitize_text(fixture["text"], ner_mode="off")
        detected = [value for item in result["replacement_map"].values() for value in [item]]
        expected = fixture["expected"]
        # Category-aware multiset intersection, with no raw text in the artifact.
        remaining = list(detected)
        matched = 0
        for category in expected:
            if category in remaining:
                remaining.remove(category)
                matched += 1
        ctp, cfn, cfp = matched, len(expected) - matched, len(remaining)
        leaks = sum(1 for raw in fixture["raw"] if raw in result["sanitized_text"])
        tp += ctp; fp += cfp; fn += cfn
        expected_entities += len(expected); leak_entities += leaks
        case_rows.append({"case_id": fixture["id"], "expected_entity_count": len(expected), "detected_entity_count": len(detected), "tp": ctp, "fp": cfp, "fn": cfn, "leaked_entity_count": leaks, "ner_mode": result.get("name_ner_status")})
    return {"scope": "synthetic deterministic identifier regex only; names excluded because ner_mode=off", **binary_entity_metrics(tp, fp, fn, leak_entities, expected_entities),
            "case_count": len(case_rows), "cases": case_rows}


def main() -> None:
    out = evaluate()
    path = Path(__file__).resolve().parent / "results" / "privacy_synthetic.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"artifact": str(path), "summary": {k: v for k, v in out.items() if k != "cases"}}, indent=2))

if __name__ == "__main__":
    main()
