"""Source-aware scoring for the isolated Step 4H experiment."""
from __future__ import annotations

import math

from ai.rag.retrieval.reranker import rerank_section_candidates
from evaluation.experiments.lawaid_e1_e4.step4f_channels import CHANNELS


def checked_unit_vector(vector, dimension=768, tolerance=1e-4):
    if len(vector) != dimension or not all(math.isfinite(float(x)) for x in vector):
        raise ValueError('Invalid embedding dimension or nonfinite component')
    norm = math.sqrt(sum(float(x) ** 2 for x in vector))
    if abs(norm - 1.0) > tolerance:
        raise ValueError(f'Unit-vector conversion requires unit norm, observed {norm}')
    return norm


def fuse_source_aware(channels, rrf_k=60, bonus_weight=0.1):
    """Keep RRF ranks unchanged. Only dense distances may supply a semantic bonus."""
    if set(channels) != set(CHANNELS):
        raise ValueError('All channels are required')
    candidates, sections, order = [], {}, {}
    for channel in CHANNELS:
        for rank, item in enumerate(channels[channel], 1):
            sec = str(item.get('section', '')).strip()
            if not sec or not item.get('id'):
                raise ValueError('Candidate missing section or document ID')
            order.setdefault(sec, len(order))
            entry = sections.setdefault(sec, {'ranks': {}, 'dense_distance': None, 'documents': {}})
            entry['ranks'][channel] = min(rank, entry['ranks'].get(channel, rank))
            entry['documents'].setdefault(channel, []).append({
                'document_id': item['id'], 'rank': rank, 'channel_distance': item.get('distance')})
            if channel == 'dense':
                distance = item.get('distance')
                if distance is None or not math.isfinite(float(distance)) or float(distance) < 0:
                    raise ValueError('Dense candidate has invalid measured distance')
                previous = entry['dense_distance']
                entry['dense_distance'] = float(distance) if previous is None else min(previous, float(distance))
            candidate = {**item, 'section': sec, 'query': channel, 'rank': rank}
            if candidate.get('distance') is None:
                candidate.pop('distance', None)
            candidates.append(candidate)
    # Use the existing section grouping and rank fusion. Its mixed-source
    # similarity fields are deliberately discarded.
    fused = rerank_section_candidates(candidates, top_k=None, rrf_k=rrf_k)
    output = []
    for row in fused:
        sec = row['section']
        entry = sections[sec]
        ranks = entry['ranks']
        terms = sorted(((ch, 1 / (rrf_k + rank)) for ch, rank in ranks.items()),
                       key=lambda pair: pair[1], reverse=True)
        components = {ch: 0.0 for ch in CHANNELS}
        for (ch, term), weight in zip(terms, (1.0, .5, .25, .125)):
            components[ch] = term * weight
        weighted = sum(term * weight for (_, term), weight in zip(terms, (1.0, .5, .25, .125)))
        distance = entry['dense_distance']
        similarity = None if distance is None else max(0.0, 1.0 - distance / 2.0)
        bonus = 0.0 if similarity is None else bonus_weight * similarity
        output.append({'section_id': sec, 'section_heading': row.get('title', ''),
            'channel_ranks': ranks, 'candidate_sources': sorted(ranks),
            'source_documents': entry['documents'],
            'rrf_components': components, 'standard_rrf': sum(t for _, t in terms),
            'weighted_rrf': weighted, 'dense_distance': distance, 'best_distance': distance,
            'best_similarity': similarity, 'similarity_bonus': bonus,
            'final_score': round(weighted + bonus, 6)})
    output.sort(key=lambda row: (-row['final_score'], order[row['section_id']]))
    return [{**row, 'final_rank': i} for i, row in enumerate(output, 1)]
