"""Research-only orchestration of the existing LawAid retrieval channels."""
from __future__ import annotations

from typing import Any, Callable
from contextlib import redirect_stdout
from io import StringIO

from ai.rag.retrieval.retrieve_bns import _extract_offence_keywords, _keyword_fallback_search
from ai.rag.retrieval.reranker import rerank_section_candidates

CHANNELS = ("dense", "canonical_title", "keyword")


class ObservedCollection:
    """Detect errors swallowed by the existing keyword helper's fallback handler."""

    def __init__(self, collection: Any):
        self.collection = collection
        self.errors: list[Exception] = []

    def get(self, *args: Any, **kwargs: Any) -> Any:
        try:
            return self.collection.get(*args, **kwargs)
        except Exception as exc:
            self.errors.append(exc)
            raise


def collect_channels(query: str, depth: int, collection: Any,
                     dense_search: Callable[..., list[dict]],
                     keyword_search: Callable[..., list[dict]] = _keyword_fallback_search
                     ) -> tuple[dict[str, list[dict]], dict[str, Any]]:
    if depth < 1:
        raise ValueError("Candidate depth must be positive")
    dense = list(dense_search(query, depth))
    if not dense:
        raise RuntimeError("Dense channel returned no candidates")
    if any(row.get("retrieval_method") != "semantic_vector_search" for row in dense):
        raise RuntimeError("Dense channel returned a non-dense candidate")
    titles = []
    seen = set()
    terms = _extract_offence_keywords(query)
    for term in terms:
        # Same exact metadata predicate and priority as retrieve_bns.retrieve.
        result = collection.get(where={"title": term.capitalize() + "."}, include=["documents", "metadatas"])
        for doc_id, metadata in zip(result["ids"], result["metadatas"]):
            if doc_id in seen:
                continue
            seen.add(doc_id)
            titles.append({**(metadata or {}), "id": doc_id, "distance": 0.05,
                           "retrieval_method": "canonical_title_match"})
    titles = titles[:depth]
    observed = ObservedCollection(collection)
    messages = StringIO()
    with redirect_stdout(messages):
        keywords = list(keyword_search(observed, query, top_k=depth, seen_ids=set()))
    if observed.errors:
        raise RuntimeError("Keyword collection read failed") from observed.errors[0]
    if "[Keyword Fallback Search Notice]" in messages.getvalue():
        raise RuntimeError("Existing keyword helper reported a failure")
    channels = dict(zip(CHANNELS, (dense[:depth], titles, keywords[:depth])))
    for channel, items in channels.items():
        if len({x.get("id") for x in items}) != len(items) or any(not x.get("id") for x in items):
            raise RuntimeError(f"Invalid document IDs in {channel}")
    return channels, {"dense": "invoked", "canonical_title": "invoked" if terms else "invoked_no_matching_terms",
                      "title_lookup_count": len(terms), "keyword": "invoked"}


def fuse_channels(channels: dict[str, list[dict]], rrf_k: int = 60, bonus_weight: float = 0.1
                  ) -> list[dict]:
    """Use the existing section reranker with one rank list per channel.

    Distances retain their original channel semantics. The existing reranker
    transforms all distances, including heuristic title/keyword distances.
    """
    if set(channels) != set(CHANNELS):
        raise ValueError("Every configured channel must be present")
    candidates = []
    sources: dict[str, set[str]] = {}
    for channel in CHANNELS:
        for rank, item in enumerate(channels[channel], 1):
            section = str(item.get("section", "")).strip()
            if not section:
                raise ValueError("Candidate has no section ID")
            sources.setdefault(section, set()).add(channel)
            candidates.append({**item, "query": channel, "rank": rank})
    # The repository reranker applies diminishing weights to the best rank per
    # query key and a fixed 0.1 bonus. Reconstruct components at full precision
    # to apply the configured bonus weight and expose both RRF definitions.
    fused = rerank_section_candidates(candidates, top_k=None, rrf_k=rrf_k)
    ranks: dict[str, dict[str, int]] = {}
    for item in candidates:
        sec, channel, rank = str(item["section"]).strip(), item["query"], item["rank"]
        ranks.setdefault(sec, {})[channel] = min(rank, ranks.get(sec, {}).get(channel, rank))
    output = []
    for row in fused:
        section = str(row["section"])
        terms = sorted((1 / (rrf_k + rank) for rank in ranks[section].values()), reverse=True)
        standard = sum(terms)
        weighted = sum(t * w for t, w in zip(terms[:4], (1.0, 0.5, 0.25, 0.125)))
        bonus = bonus_weight * float(row["best_similarity"])
        output.append({"section_id": section, "section_heading": row.get("title", ""),
                       "standard_rrf": standard, "weighted_rrf": weighted,
                       "similarity_bonus": bonus, "final_score": round(weighted + bonus, 6),
                       "channel_ranks": ranks[section], "candidate_sources": sorted(sources[section]),
                       "best_distance": row["best_distance"], "best_similarity": row["best_similarity"]})
    output.sort(key=lambda r: r["final_score"], reverse=True)
    return [{**row, "final_rank": i} for i, row in enumerate(output, 1)]
