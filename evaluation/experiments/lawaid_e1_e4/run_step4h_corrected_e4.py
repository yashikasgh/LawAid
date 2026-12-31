"""Run only source-aware E4 on the isolated snapshot."""
from __future__ import annotations

import json
import time
import traceback
from datetime import datetime, timezone
from unittest.mock import patch

import ollama

from evaluation.experiments.lawaid_e1_e4 import run_step4c_section_top20 as base
from evaluation.experiments.lawaid_e1_e4 import run_step4f_corrected_e4 as prior
from evaluation.experiments.lawaid_e1_e4.step4f_channels import CHANNELS, collect_channels
from evaluation.experiments.lawaid_e1_e4.step4h_scores import checked_unit_vector, fuse_source_aware
from evaluation.experiments.lawaid_e1_e4.run_step4f_corrected_e4 import write_json, write_jsonl, write_csv

OLD = base.OUT_ROOT / 'step4f_corrected_e4_20261230T222650903480Z'
OLD_STATUS = 'E4_SCORE_PROVENANCE_INVALID_SUPERSEDED'


class CheckedEmbeddingClient:
    def __init__(self, local):
        self.local = local
        self.norms = []
        self.last_vector = None

    def embed(self, *args, **kwargs):
        response = self.local.embed(*args, **kwargs)
        vectors = response.get('embeddings', [])
        if len(vectors) != 1:
            raise ValueError('Expected one query embedding')
        self.norms.append(checked_unit_vector(vectors[0], base.DIMENSION))
        self.last_vector = vectors[0]
        return response


def compare(case_id, current, baseline):
    now = [r['section_id'] for r in current]
    old = [r['section_id'] for r in baseline]
    old_rank = {s: i for i, s in enumerate(old, 1)}
    new_rank = {s: i for i, s in enumerate(now, 1)}
    common = set(now) & set(old)
    return {'case_id': case_id, 'top5_shared': len(set(now[:5]) & set(old[:5])),
        'top10_shared': len(set(now[:10]) & set(old[:10])),
        'top20_jaccard': len(common) / len(set(now) | set(old)) if now or old else None,
        'ordered_equal': now == old, 'added': sorted(set(now)-set(old)), 'removed': sorted(set(old)-set(now)),
        'rank_changes': [{'section_id': s, 'e2_rank': old_rank[s], 'e4_rank': new_rank[s],
                          'change': new_rank[s]-old_rank[s]} for s in sorted(common)],
        'substantial_movement_definition': 'absolute rank change >= 5',
        'substantial_moves': [s for s in sorted(common) if abs(new_rank[s]-old_rank[s]) >= 5]}


def main():
    config = json.loads(prior.CONFIG.read_text(encoding='utf-8-sig'))
    if (config['embedding_model'] != base.MODEL or config['expected_embedding_dimension'] != base.DIMENSION
            or config['rrf_k'] != 60 or config['similarity_bonus_weight'] != .1
            or config['reranking_method'] != 'rrf' or config['top_k'] != 20):
        raise RuntimeError('Unexpected E4 scoring configuration')
    cases, collection, packets = base.verify_inputs()
    configuration = collection.configuration
    if configuration['hnsw']['space'] != 'l2':
        raise RuntimeError('Expected squared L2 snapshot')
    data = collection.get(include=['embeddings'])
    doc_norms = [checked_unit_vector(v, base.DIMENSION) for v in data['embeddings']]
    local = ollama.Client(host='http://127.0.0.1:11434', timeout=60.0)
    model = next((m for m in local.list().models if m.model == base.MODEL), None)
    if getattr(model, 'digest', None) != base.DIGEST:
        raise RuntimeError('Model digest mismatch or model absent')
    checked = CheckedEmbeddingClient(local)
    checked.embed(model=base.MODEL, input='Step 4H dimension and norm check')
    from ai.security.privacy_gateway import sanitize_text
    from ai.rag.retrieval import retrieve_bns
    from evaluation.research_retrieval import retrieve_research

    protected = [base.E1_FILE, base.E1_LATENCY_FILE, base.E1_MANIFEST, base.STEP4B_MANIFEST,
                 *base.STEP4B_FILES.values(), *base.PACKETS, *[p for p in prior.PREVIOUS.iterdir() if p.is_file()],
                 *[p for p in OLD.iterdir() if p.is_file()]]
    hashes = {str(p.relative_to(base.ROOT)): base.sha(p) for p in protected}
    old = base.jsonl(prior.PREVIOUS / 'section_level_rankings.jsonl')
    run_id = datetime.now(timezone.utc).strftime('step4h_corrected_e4_%Y%m%dT%H%M%S%fZ')
    out = base.OUT_ROOT / run_id
    out.mkdir(exist_ok=False)
    sections, docs, counts, scores, times, validations, comparisons = [], [], [], [], [], [], []
    try:
        for case in cases:
            cid = case['case_id']
            start = time.perf_counter()
            query = sanitize_text(case['complaint_narrative'])['sanitized_text']
            def dense_search(q, depth):
                checked.last_vector = None
                # Capture and validate the very vector passed by retrieve_bns to Chroma.
                with patch.object(retrieve_bns, 'OLLAMA_EMBED_CLIENT', checked):
                    rows = retrieve_research(q, top_k=depth, retrieval_mode='dense', db_path=base.SNAPSHOT_DB,
                        collection_name=base.COLLECTION_NAME, embedding_model=base.MODEL,
                        expected_dimension=base.DIMENSION, ollama_client=local)
                if checked.last_vector is None:
                    raise RuntimeError('Dense retrieval did not generate a query vector')
                # Check raw Chroma distances rather than accepting retrieve_bns's
                # placeholder distance when a distance is missing.
                raw = collection.query(query_embeddings=[checked.last_vector], n_results=depth,
                                       include=['distances'])
                distances = dict(zip(raw['ids'][0], raw['distances'][0]))
                for row in rows:
                    distance = distances.get(row['id'])
                    if distance is None or abs(float(distance) - float(row['distance'])) > 1e-6:
                        raise RuntimeError('Dense distance differs from raw Chroma measurement')
                return rows
            channels, attempts = collect_channels(query, 60, collection, dense_search)
            fused = fuse_source_aware(channels, 60, .1)
            if len(fused) < 20:
                raise RuntimeError(f'{cid}: insufficient unique sections')
            for ch in CHANNELS:
                items = channels[ch]
                counts.append({'case_id': cid, 'channel': ch, 'invocation': attempts[ch],
                    'title_lookup_count': attempts['title_lookup_count'] if ch == 'canonical_title' else '',
                    'candidates': len(items), 'unique_sections': len({str(x['section']) for x in items})})
                for rank, item in enumerate(items, 1):
                    docs.append({'case_id': cid, 'channel': ch, 'document_rank': rank, 'document_id': item['id'],
                        'section_id': str(item['section']), 'section_heading': item.get('title'),
                        'channel_distance': item.get('distance'), 'dense_distance': item.get('distance') if ch == 'dense' else None})
            dense_min = {}
            for item in channels['dense']:
                sid = str(item['section']).strip()
                dense_min[sid] = min(dense_min.get(sid, float('inf')), float(item['distance']))
            for item in fused:
                sid = item['section_id']
                expected = dense_min.get(sid)
                valid = item['dense_distance'] == expected and (expected is not None or
                    (item['best_similarity'] is None and item['similarity_bonus'] == 0))
                if not valid:
                    raise RuntimeError(f'{cid}: score provenance mismatch for {sid}')
                validations.append({'case_id': cid, 'section_id': sid, 'dense_distance': expected,
                    'best_similarity': item['best_similarity'], 'similarity_bonus': item['similarity_bonus'], 'valid': valid})
            final = fused[:20]
            sections.extend({'case_id': cid, **item} for item in final)
            scores.extend({'case_id': cid, 'section_id': r['section_id'], 'rank': r['final_rank'],
                **r['rrf_components'], 'weighted_rrf': r['weighted_rrf'], 'standard_rrf': r['standard_rrf'],
                'dense_distance': r['dense_distance'], 'best_similarity': r['best_similarity'],
                'similarity_bonus': r['similarity_bonus'], 'final_score': r['final_score']} for r in final)
            baseline = [r for r in old if r['method'] == 'E2' and r['case_id'] == cid]
            comparisons.append(compare(cid, final, baseline))
            times.append({'case_id': cid, 'total_ms': round((time.perf_counter()-start)*1000, 3)})
        if base.record_digest(collection.get(include=['documents', 'metadatas', 'embeddings'])) != base.SNAPSHOT_SHA:
            raise RuntimeError('Snapshot changed')
        if any(base.sha(base.ROOT / p) != h for p, h in hashes.items()):
            raise RuntimeError('Protected artifact changed')
        write_jsonl(out / 'e4_corrected_section_rankings.jsonl', sections)
        write_jsonl(out / 'e4_document_candidate_rankings.jsonl', docs)
        write_csv(out / 'e4_channel_contribution.csv', counts)
        write_csv(out / 'e4_rrf_score_breakdown.csv', scores)
        write_csv(out / 'e4_latency_metrics.csv', times)
        write_csv(out / 'score_provenance_validation.csv', validations)
        write_json(out / 'e4_vs_e2.json', comparisons)
        write_json(out / 'e4_configuration.json', {'model': base.MODEL, 'digest': base.DIGEST,
            'snapshot': str(base.SNAPSHOT_DB), 'collection': base.COLLECTION_NAME, 'distance': 'squared_l2',
            'depth_per_channel': 60, 'rrf_k': 60, 'rank_origin': 1, 'bonus_weight': .1,
            'conversion': 'max(0, 1 - squared_l2/2); unit norms checked within 1e-4',
            'source_config_sha256': base.sha(prior.CONFIG), 'previous_e4_status': OLD_STATUS})
        (out / 'e4_run_summary.md').write_text(f'# Step 4H exploratory E4\n\nCompleted {len(times)}/8 cases. '
            'See score provenance validation, E2 comparisons and channel counts. Official benchmark BLOCKED.\n', encoding='utf-8')
        write_json(out / 'e4_manifest.json', {'run_id': run_id, 'timestamp_utc': datetime.now(timezone.utc).isoformat(),
            'completed_cases': len(times), 'model_digest': base.DIGEST, 'dimension': base.DIMENSION,
            'snapshot_sha256': base.SNAPSHOT_SHA, 'packet_sha256': packets, 'protected_sha256_unchanged': hashes,
            'document_norm_range': [min(doc_norms), max(doc_norms)], 'query_norms': checked.norms,
            'semantic_bonus_count': sum(r['similarity_bonus'] > 0 for r in sections),
            'keyword_only_zero_bonus': sum(r['candidate_sources'] == ['keyword'] and r['similarity_bonus'] == 0 for r in sections),
            'previous_e4_status': OLD_STATUS, 'official_benchmark_status': 'BLOCKED',
            'relevance_metrics': 'N/A_NO_ADJUDICATED_GOLD', 'external_llm_calls': 0,
            'output_sha256': {p.name: base.sha(p) for p in out.iterdir() if p.is_file()}})
        print(out)
    except Exception:
        (out / 'failure_traceback.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise


if __name__ == '__main__':
    main()
