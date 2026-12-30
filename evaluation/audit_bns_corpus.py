from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import chromadb

ROOT = Path(__file__).resolve().parents[1]
INDEX_DIR = ROOT / "evaluation" / "data" / "chroma_lawaid_research_nomic_v1"
COLLECTION_NAME = "lawaid_research_nomic_v1"
ENRICHED_PATH = ROOT / "ai" / "rag" / "data" / "processed" / "bns_sections_enriched.json"
DOCUMENTS_PATH = ROOT / "ai" / "rag" / "data" / "processed" / "documents.json"
RAW_PDF_PATH = ROOT / "ai" / "rag" / "data" / "raw" / "bns_raw.pdf"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def norm_text(value: str) -> str:
    return " ".join(value.split()).replace("\uFFFD", "�")


def audit() -> dict[str, Any]:
    enriched = json.loads(ENRICHED_PATH.read_text(encoding="utf-8"))
    expected_all = json.loads(DOCUMENTS_PATH.read_text(encoding="utf-8"))
    expected = [item for item in expected_all if item.get("metadata", {}).get("act") == "BNS"]
    source_by_num = {str(item["number"]): item for item in enriched}

    client = chromadb.PersistentClient(path=str(INDEX_DIR))
    collection = client.get_collection(COLLECTION_NAME, embedding_function=None)
    indexed = collection.get(include=["documents", "metadatas"])
    actual_by_id = {str(doc_id): {"text": text, "metadata": meta or {}}
                    for doc_id, text, meta in zip(indexed["ids"], indexed["documents"], indexed["metadatas"])}
    expected_by_id = {str(item["id"]): item for item in expected}

    missing_ids = sorted(set(expected_by_id) - set(actual_by_id))
    unexpected_ids = sorted(set(actual_by_id) - set(expected_by_id))
    duplicate_expected_ids = sorted(key for key, count in Counter(str(item["id"]) for item in expected).items() if count > 1)
    duplicate_index_ids = len(indexed["ids"]) - len(actual_by_id)
    text_mismatches = []
    metadata_mismatches = []
    malformed = []
    unknown_sections = []
    title_mismatches = []
    source_text_mismatches = []
    duplicate_text_groups: dict[str, list[str]] = defaultdict(list)
    indexed_section_nums = set()

    for doc_id, actual in actual_by_id.items():
        text = actual["text"] or ""
        metadata = actual["metadata"]
        duplicate_text_groups[hashlib.sha256(text.encode("utf-8")).hexdigest()].append(doc_id)
        if not text.strip() or metadata.get("act") != "BNS" or not metadata.get("title"):
            malformed.append({"id": doc_id, "issue": "empty_text_or_missing_BNS_act_or_title"})
        section = str(metadata.get("section", "")).strip()
        if not section.isdigit() or not (1 <= int(section) <= 358):
            malformed.append({"id": doc_id, "issue": "invalid_section_number", "value": section})
        else:
            indexed_section_nums.add(section)
        source = source_by_num.get(section)
        if source is None:
            unknown_sections.append({"id": doc_id, "section": section})
        elif metadata.get("title") != source.get("title"):
            title_mismatches.append({"id": doc_id, "section": section,
                                     "indexed_title": metadata.get("title"), "source_title": source.get("title")})
        expected_doc = expected_by_id.get(doc_id)
        if expected_doc is not None:
            if text != expected_doc.get("text", ""):
                text_mismatches.append(doc_id)
            if metadata != expected_doc.get("metadata", {}):
                metadata_mismatches.append(doc_id)
            if source is not None:
                start_marker = "Legal Text:\n"
                end_marker = "\n\nSchedule I Classification\n\n"
                start = text.find(start_marker)
                end = text.find(end_marker, start + len(start_marker)) if start >= 0 else -1
                if start < 0 or end < 0:
                    source_text_mismatches.append({"id": doc_id, "issue": "legal_text_block_not_parseable"})
                else:
                    embedded_legal_text = text[start + len(start_marker):end]
                    raw_legal_text = source.get("text", "")
                    statement_marker = "STATEMENT OF OBJECTS AND REASONS"
                    if statement_marker in raw_legal_text:
                        raw_legal_text = raw_legal_text.split(statement_marker)[0].rstrip()
                    if norm_text(embedded_legal_text) != norm_text(raw_legal_text):
                        source_text_mismatches.append({"id": doc_id, "issue": "legal_text_differs_from_enriched_source"})

    duplicate_texts = [ids for ids in duplicate_text_groups.values() if len(ids) > 1]
    expected_sections = {str(item["number"]) for item in enriched}
    missing_sections = sorted(expected_sections - indexed_section_nums, key=int)
    extra_sections = sorted(indexed_section_nums - expected_sections, key=int)
    source_file_stats = {}
    for path in (ENRICHED_PATH, DOCUMENTS_PATH, RAW_PDF_PATH):
        stat = path.stat()
        source_file_stats[str(path.relative_to(ROOT))] = {
            "bytes": stat.st_size,
            "sha256": sha256(path),
            "filesystem_mtime_utc": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
        }
    try:
        import fitz
        pdf = fitz.open(RAW_PDF_PATH)
        pdf_metadata = pdf.metadata
        pdf.close()
    except Exception as exc:
        pdf_metadata = {"read_error": type(exc).__name__}

    metadata = collection.metadata or {}
    findings = {
        "missing_ids": missing_ids,
        "unexpected_ids": unexpected_ids,
        "duplicate_expected_ids": duplicate_expected_ids,
        "duplicate_index_ids": duplicate_index_ids,
        "text_mismatches_vs_documents_json": text_mismatches,
        "metadata_mismatches_vs_documents_json": metadata_mismatches,
        "malformed_records": malformed,
        "unknown_sections": unknown_sections,
        "title_mismatches_vs_enriched_source": title_mismatches,
        "source_legal_text_mismatches": source_text_mismatches,
        "duplicate_full_text_groups": duplicate_texts,
        "missing_source_sections": missing_sections,
        "extra_index_sections": extra_sections,
    }
    total_findings = sum(len(v) if isinstance(v, list) else int(v) for v in findings.values())
    return {
        "audit_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "collection_path": str(INDEX_DIR.resolve()),
        "collection_name": COLLECTION_NAME,
        "collection_metadata": metadata,
        "indexed_document_count": collection.count(),
        "indexed_distinct_section_count": len(indexed_section_nums),
        "expected_bns_document_count": len(expected),
        "expected_canonical_section_count": len(enriched),
        "source_files": source_file_stats,
        "local_pdf_metadata": pdf_metadata,
        "source_url": "https://www.indiacode.nic.in/bitstream/123456789/20062/1/a202345.pdf",
        "retrieval_date": "not recorded in repository; filesystem timestamps are not treated as retrieval dates",
        "enriched_dataset_writer_found": False,
        "findings": findings,
        "finding_count": total_findings,
        "index_read_only": True,
    }


def write_report(report: dict[str, Any], output_path: Path | None = None) -> Path:
    output_path = output_path or ROOT / "research" / "BNS_CORPUS_AUDIT.md"
    json_path = ROOT / "evaluation" / "results" / "bns_corpus_audit.json"
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    counts = {key: (len(value) if isinstance(value, list) else value) for key, value in report["findings"].items()}
    lines = [
        "# BNS corpus audit",
        "",
        f"Audit time (UTC): {report['audit_timestamp_utc']}",
        "",
        "## Scope and source",
        "",
        f"- Research collection: `{report['collection_name']}` at `{report['collection_path']}` (read-only audit).",
        f"- Collection records: {report['indexed_document_count']}; distinct indexed sections: {report['indexed_distinct_section_count']}.",
        f"- Expected BNS records from `documents.json` filtered by `metadata.act == BNS`: {report['expected_bns_document_count']}; canonical structured section rows: {report['expected_canonical_section_count']}.",
        f"- Source URL in `build_bns_dataset.py`: {report['source_url']}.",
        "- Source identity recorded by the project: Bharatiya Nyaya Sanhita, 2023 (the parser points to an India Code PDF named for Act 45 of 2023). The repository does not record an official edition/revision identifier beyond that, nor a retrieval date.",
        "- `build_bns_dataset.py` documents parsing the local `bns_raw.pdf` into `bns_sections.json`. `build_documents.py` reads `bns_sections_enriched.json` and writes the mixed BNS/BNSS `documents.json`; this audit filtered BNS rows only.",
        "- Transformations checked: research documents exactly equal the BNS rows in `documents.json`; their legal-text block is compared after whitespace normalization against the enriched section text with the `STATEMENT OF OBJECTS AND REASONS` suffix removed, matching the local build transformation. No legal wording was changed by this audit.",
        "- No active source-code writer for `bns_sections_enriched.json` was found. Its enrichment derivation and retrieval date are not established. File-system mtime is recorded as file metadata only, not asserted as retrieval date.",
        "- Local file sizes and SHA-256 checksums:",
    ]
    lines.extend(f"  - `{name}`: {stats['bytes']} bytes; SHA-256 `{stats['sha256']}`" for name, stats in report["source_files"].items())
    lines += [
        "- Local PDF metadata (which does not establish retrieval date or authenticity): " + json.dumps(report["local_pdf_metadata"], ensure_ascii=False),
        "",
        "## Record-level checks",
        "",
        "Every research collection record was compared with the corresponding BNS row in `documents.json` for exact text and metadata. Section number/title were checked against `bns_sections_enriched.json`; the legal-text block was whitespace-normalized and compared with the local enriched section text after the transformation implemented by `build_documents.py` (truncating any statement-of-objects suffix). No record was repaired during this audit.",
        "",
        f"Total detected finding count: **{report['finding_count']}**.",
        "",
        "| Check | Finding count |",
        "|---|---:|",
    ]
    lines.extend(f"| `{key}` | {value} |" for key, value in counts.items())
    lines += ["", "## Findings and caveats", "", "- Any nonzero finding is listed with record IDs in the JSON report; inspect it before using the index for a benchmark.", "- Exact equality with local processed files verifies index-copy integrity, not independent legal correctness of the processed corpus.", "- The project contains an India Code source URL and a local BNS PDF. This audit did not fetch an external copy or assert that the local file is the currently published authoritative edition.", "- No correction or reindexing was performed; the existing research and production collections remain untouched.", ""]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def main() -> None:
    report = audit()
    output = write_report(report)
    print(json.dumps({"report": str(output), "finding_count": report["finding_count"],
                      "indexed_document_count": report["indexed_document_count"],
                      "indexed_distinct_section_count": report["indexed_distinct_section_count"]}, indent=2))

if __name__ == "__main__":
    main()
