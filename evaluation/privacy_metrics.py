from __future__ import annotations


def binary_entity_metrics(true_positive: int, false_positive: int, false_negative: int, leaked: int = 0, expected: int = 0) -> dict:
    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1,
            "sensitive_entity_leakage_rate": leaked / expected if expected else None,
            "false_redaction_count": false_positive}
