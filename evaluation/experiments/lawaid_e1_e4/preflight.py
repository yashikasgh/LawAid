"""Fail-closed, read-only gate check for future LawAid retrieval experiments.

It validates an operator-supplied approval manifest and never runs retrieval,
opens a database, generates embeddings, or changes experiment artifacts.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

REQUIRED_APPROVALS = (
    "statutory_corpus", "case_privacy_and_legal_fidelity", "institutional_governance",
    "secure_reviewer_access", "reviewer_qualifications", "independent_annotations",
    "human_adjudication", "relevance_policy", "query_set", "experiment_configuration",
)


def check_manifest(manifest: dict[str, Any]) -> list[str]:
    """Return blockers. Each approval requires status APPROVED and an evidence reference."""
    blockers: list[str] = []
    approvals = manifest.get("approvals")
    if not isinstance(approvals, dict):
        return ["approvals object missing"]
    for name in REQUIRED_APPROVALS:
        record = approvals.get(name)
        if not isinstance(record, dict):
            blockers.append(f"{name}: approval record missing")
        elif record.get("status") != "APPROVED" or not str(record.get("evidence_reference", "")).strip():
            blockers.append(f"{name}: status/evidence not approved")
    for key in ("approved_corpus_sha256", "adjudicated_dataset_sha256", "frozen_query_sha256",
                "frozen_config_sha256"):
        value = str(manifest.get(key, ""))
        if len(value) != 64 or any(ch not in "0123456789abcdefABCDEF" for ch in value):
            blockers.append(f"{key}: missing valid SHA-256")
    collection = manifest.get("experiment_collection")
    if not isinstance(collection, dict) or collection.get("status") != "NEW_ISOLATED_APPROVED_COLLECTION":
        blockers.append("experiment_collection: must identify a newly built approved isolated collection")
    elif not str(collection.get("path", "")).strip():
        blockers.append("experiment_collection: path is required")
    elif str(collection.get("path", "")).replace("\\", "/").casefold() in {
        "ai/rag/data/chroma_db", "evaluation/data/chroma_lawaid_research_nomic_v1"
    }:
        blockers.append("experiment_collection: production and existing research paths are prohibited")
    if manifest.get("production_or_existing_research_collection_modified") is not False:
        blockers.append("production_or_existing_research_collection_modified must be false")
    return blockers


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="operator-approved readiness manifest")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    blockers = check_manifest(manifest)
    print(json.dumps({"status": "READY" if not blockers else "BLOCKED",
                      "blocker_count": len(blockers), "blockers": blockers,
                      "retrieval_executed": False, "database_opened": False}, indent=2))
    return 0 if not blockers else 2


if __name__ == "__main__":
    raise SystemExit(main())
