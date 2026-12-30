from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import chromadb
import ollama

ROOT = Path(__file__).resolve().parents[1]
COLLECTION_NAME = "lawaid_research_nomic_v1"
EMBEDDING_MODEL = "nomic-embed-text:latest"
EMBEDDING_DIMENSION = 768
INDEX_DIR = ROOT / "evaluation" / "data" / "chroma_lawaid_research_nomic_v1"
DOCUMENTS_PATH = ROOT / "ai" / "rag" / "data" / "processed" / "documents.json"
BNS_SECTIONS_PATH = ROOT / "ai" / "rag" / "data" / "processed" / "bns_sections_enriched.json"
RAW_BNS_PDF_PATH = ROOT / "ai" / "rag" / "data" / "raw" / "bns_raw.pdf"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_bns_documents(documents_path: Path) -> list[dict[str, Any]]:
    source = json.loads(documents_path.read_text(encoding="utf-8"))
    docs = [row for row in source if row.get("metadata", {}).get("act") == "BNS"]
    if not docs:
        raise ValueError(f"No BNS documents found in {documents_path}")
    ids = [str(row.get("id", "")) for row in docs]
    if any(not value for value in ids) or len(ids) != len(set(ids)):
        raise ValueError("BNS source contains empty or duplicate document IDs")
    for row in docs:
        if not isinstance(row.get("text"), str) or not row["text"].strip():
            raise ValueError(f"BNS document {row.get('id')} has no text")
        metadata = row.get("metadata")
        if not isinstance(metadata, dict):
            raise ValueError(f"BNS document {row.get('id')} has invalid metadata")
        if not metadata.get("title") or metadata.get("section") is None:
            raise ValueError(f"BNS document {row.get('id')} lacks section/title metadata")
        if any(value is None or isinstance(value, (dict, list)) for value in metadata.values()):
            raise ValueError(f"BNS document {row.get('id')} has non-scalar Chroma metadata")
    return docs


def _model_digest(ollama_client: Any, model: str) -> str | None:
    try:
        result = ollama_client.list()
        models = getattr(result, "models", []) or []
        for item in models:
            if getattr(item, "model", None) == model:
                return getattr(item, "digest", None)
            if isinstance(item, dict) and item.get("model") == model:
                return item.get("digest")
    except Exception:
        return None
    return None


def _embed_documents(docs: list[dict[str, Any]], ollama_client: Any, batch_size: int) -> list[list[float]]:
    vectors: list[list[float]] = []
    for start in range(0, len(docs), batch_size):
        batch = docs[start:start + batch_size]
        try:
            response = ollama_client.embed(model=EMBEDDING_MODEL, input=[row["text"] for row in batch])
        except Exception as exc:
            raise RuntimeError(f"Ollama embedding failed for document batch starting at {start}; no fallback is permitted") from exc
        batch_vectors = response.get("embeddings", [])
        if len(batch_vectors) != len(batch):
            raise RuntimeError(f"Ollama returned {len(batch_vectors)} vectors for {len(batch)} BNS documents")
        for offset, vector in enumerate(batch_vectors):
            if not isinstance(vector, list) or len(vector) != EMBEDDING_DIMENSION:
                actual = len(vector) if isinstance(vector, (list, tuple)) else "invalid"
                raise ValueError(f"Embedding dimension for BNS document {batch[offset]['id']} is {actual}; expected {EMBEDDING_DIMENSION}")
            vectors.append(vector)
    return vectors


def build_research_index(
    *,
    db_path: Path = INDEX_DIR,
    documents_path: Path = DOCUMENTS_PATH,
    bns_sections_path: Path = BNS_SECTIONS_PATH,
    raw_pdf_path: Path = RAW_BNS_PDF_PATH,
    production_db_path: Path | None = None,
    ollama_client: Any | None = None,
    chroma_client: Any | None = None,
    batch_size: int = 32,
) -> dict[str, Any]:
    """Build a new isolated research collection; never mutates production or overwrites an existing research collection."""
    from ai.rag.parser.build_bns_dataset import SOURCE_URL
    from ai.rag.retrieval.retrieve_bns import DB_PATH as PRODUCTION_DB_PATH

    production_path = Path(production_db_path or PRODUCTION_DB_PATH).resolve()
    target_path = Path(db_path).resolve()
    if target_path == production_path:
        raise ValueError("Research index path must differ from the production Chroma path")
    if COLLECTION_NAME == "lawaid":
        raise AssertionError("Research collection name must remain isolated from production")
    if not documents_path.is_file() or not bns_sections_path.is_file() or not raw_pdf_path.is_file():
        raise FileNotFoundError("Required processed BNS documents, canonical sections, or source PDF is missing")
    if batch_size < 1:
        raise ValueError("batch_size must be positive")

    docs = _load_bns_documents(documents_path)
    client = ollama_client or ollama.Client(host="http://127.0.0.1:11434", timeout=300.0)
    model_digest = _model_digest(client, EMBEDDING_MODEL)
    # Embed and validate the full corpus before creating a persistent collection.
    vectors = _embed_documents(docs, client, batch_size)
    distinct_sections = len({str(row["metadata"]["section"]) for row in docs})
    created_at = datetime.now(timezone.utc).isoformat()
    bns_checksum = _sha256(bns_sections_path)
    documents_checksum = _sha256(documents_path)
    raw_pdf_checksum = _sha256(raw_pdf_path)
    try:
        raw_pdf_provenance_path = str(raw_pdf_path.resolve().relative_to(ROOT.resolve()))
    except ValueError:
        raw_pdf_provenance_path = str(raw_pdf_path.resolve())
    metadata: dict[str, str | int | float] = {
        "embedding_model_identifier": EMBEDDING_MODEL,
        "embedding_model_digest": model_digest or "unavailable",
        "embedding_dimension": EMBEDDING_DIMENSION,
        "bns_dataset_version": f"BNS 2023 local processed dataset; bns_sections_enriched sha256:{bns_checksum}",
        "bns_source_provenance": f"Statutory source URL {SOURCE_URL}; local PDF {raw_pdf_provenance_path} sha256:{raw_pdf_checksum}; build_bns_dataset.py parses this PDF to bns_sections.json. Indexed documents are filtered from documents.json generated by build_documents.py using bns_sections_enriched.json. No source-code writer for bns_sections_enriched.json was found, so enrichment provenance is not established.",
        "bns_enrichment_provenance_status": "writer not found in active source code",
        "dataset_file_checksum_sha256": bns_checksum,
        "indexed_documents_file_checksum_sha256": documents_checksum,
        "index_created_utc": created_at,
        "indexed_sections": distinct_sections,
        "indexed_documents": len(docs),
        "chroma_collection": COLLECTION_NAME,
    }
    persistent = chroma_client or chromadb.PersistentClient(path=str(target_path))
    existing = persistent.list_collections()
    existing_names = {item.name if hasattr(item, "name") else str(item) for item in existing}
    if COLLECTION_NAME in existing_names:
        raise FileExistsError(f"Research collection {COLLECTION_NAME} already exists at {target_path}; refusing to overwrite it")

    collection = persistent.create_collection(
        name=COLLECTION_NAME,
        metadata=metadata,
        embedding_function=None,
    )
    collection.add(
        ids=[str(row["id"]) for row in docs],
        documents=[row["text"] for row in docs],
        metadatas=[row["metadata"] for row in docs],
        embeddings=vectors,
    )
    if collection.count() != len(docs):
        raise RuntimeError(f"Inserted collection count {collection.count()} != expected {len(docs)}")
    stored = collection.get(include=["embeddings", "metadatas"], limit=len(docs))
    stored_vectors = stored.get("embeddings")
    if stored_vectors is None:
        stored_vectors = []
    if len(stored_vectors) != len(docs) or any(len(vector) != EMBEDDING_DIMENSION for vector in stored_vectors):
        raise RuntimeError("Stored research vectors failed the all-record 768-dimension validation")
    expected_metadata = {row["id"]: row["metadata"] for row in docs}
    if set(stored.get("ids", [])) != set(expected_metadata):
        raise RuntimeError("Stored research document IDs do not match the canonical BNS input")
    for doc_id, actual_metadata in zip(stored["ids"], stored["metadatas"]):
        if actual_metadata != expected_metadata[doc_id]:
            raise RuntimeError(f"Metadata preservation check failed for {doc_id}")

    report = {
        "status": "created_and_validated",
        "collection_name": COLLECTION_NAME,
        "collection_path": str(target_path),
        "embedding_model_identifier": EMBEDDING_MODEL,
        "embedding_model_digest": model_digest,
        "embedding_dimension": EMBEDDING_DIMENSION,
        "bns_dataset_version": metadata["bns_dataset_version"],
        "bns_source_provenance": metadata["bns_source_provenance"],
        "dataset_file_checksum_sha256": bns_checksum,
        "indexed_documents_file_checksum_sha256": documents_checksum,
        "index_created_utc": created_at,
        "indexed_sections": distinct_sections,
        "indexed_documents": len(docs),
        "stored_vectors_dimension_checked": len(stored_vectors),
        "production_path": str(production_path),
        "production_collection_touched": False,
    }
    return report


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Create isolated LawAid Nomic research Chroma collection.")
    parser.add_argument("--db-path", type=Path, default=INDEX_DIR)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--report", type=Path, default=ROOT / "evaluation" / "results" / "research_index_build.json")
    args = parser.parse_args()
    try:
        report = build_research_index(db_path=args.db_path, batch_size=args.batch_size)
    except Exception as exc:
        failure = {"status": "failed", "error_type": type(exc).__name__, "error": str(exc)}
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(failure, indent=2), encoding="utf-8")
        raise
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    markdown = args.report.with_suffix(".md")
    markdown.write_text("# Research vector index build\n\n```json\n" + json.dumps(report, indent=2, ensure_ascii=False) + "\n```\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
