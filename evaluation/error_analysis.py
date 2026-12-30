from __future__ import annotations


def classify_retrieval_error(row: dict) -> str:
    diagnostics = row.get("retrieval_diagnostics", [])
    if row.get("retrieval_status") == "unavailable":
        messages = " ".join(str(item.get("message", "")) for item in diagnostics).lower()
        if "dimension" in messages:
            return "embedding_dimension_or_backend_unavailable"
        return "retrieval_backend_unavailable"
    if not row.get("gold_sections"):
        return "not_scored_no_adjudicated_gold"
    retrieved = set(row.get("ranked_sections", []))
    missing = set(row["gold_sections"]) - retrieved
    if missing:
        return "relevant_section_not_retrieved"
    return "retrieval_hit"


def category_breakdown(rows: list[dict]) -> dict:
    result = {}
    for row in rows:
        category = row.get("category", "pending")
        bucket = result.setdefault(category, {"cases": 0, "scored": 0, "retrieval_hits": 0})
        bucket["cases"] += 1
        if row.get("retrieval_status") == "measured" and row.get("gold_sections"):
            bucket["scored"] += 1
            bucket["retrieval_hits"] += int(row.get("mrr", 0.0) > 0)
    return result
