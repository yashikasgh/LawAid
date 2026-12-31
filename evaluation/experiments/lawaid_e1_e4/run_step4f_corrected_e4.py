"""Run only corrected E4 on the isolated exploratory snapshot."""
from __future__ import annotations

import csv
import json
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import ollama

from evaluation.experiments.lawaid_e1_e4 import run_step4c_section_top20 as base
from evaluation.experiments.lawaid_e1_e4.step4f_channels import CHANNELS, collect_channels, fuse_channels

ROOT = base.ROOT
PREVIOUS = base.OUT_ROOT / 'step4c_section_top20_20261230T204547990351Z'
CONFIG = ROOT / 'evaluation/configs/e4_hybrid_rrf.json'


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    cases, collection, packet_hashes = base.verify_inputs()
    config = json.loads(CONFIG.read_text(encoding='utf-8-sig'))
    if (config['embedding_model'] != base.MODEL or config['expected_embedding_dimension'] != base.DIMENSION
            or config['reranking_method'] != 'rrf' or config['top_k'] != 20):
        raise RuntimeError('Unexpected E4 configuration')
    local = ollama.Client(host='http://127.0.0.1:11434', timeout=60.0)
    models = local.list().models
    model = next((m for m in models if m.model == base.MODEL), None)
    if getattr(model, 'digest', None) != base.DIGEST:
        raise RuntimeError('Ollama model digest mismatch or model missing')
    embeddings = local.embed(model=base.MODEL, input='Step 4F dimension check').embeddings
    if len(embeddings) != 1 or len(embeddings[0]) != base.DIMENSION:
        raise RuntimeError('Embedding dimension mismatch')

    from ai.security.privacy_gateway import sanitize_text
    from evaluation.research_retrieval import retrieve_research

    protected = [base.E1_FILE, base.E1_LATENCY_FILE, base.E1_MANIFEST, base.STEP4B_MANIFEST,
                 *base.STEP4B_FILES.values(), *base.PACKETS, *[p for p in PREVIOUS.iterdir() if p.is_file()]]
    hashes = {str(p.relative_to(ROOT)): base.sha(p) for p in protected}
    previous = base.jsonl(PREVIOUS / 'section_level_rankings.jsonl')
    old_e2 = {c['case_id']: [r['section_id'] for r in previous if r['method'] == 'E2' and r['case_id'] == c['case_id']]
              for c in cases}
    run_id = datetime.now(timezone.utc).strftime('step4f_corrected_e4_%Y%m%dT%H%M%S%fZ')
    out = base.OUT_ROOT / run_id
    out.mkdir(exist_ok=False)
    sections, documents, contributions, scores, latencies, comparisons = [], [], [], [], [], []

    def dense_search(query: str, depth: int) -> list[dict]:
        return retrieve_research(query, top_k=depth, retrieval_mode='dense', db_path=base.SNAPSHOT_DB,
                                 collection_name=base.COLLECTION_NAME, embedding_model=base.MODEL,
                                 expected_dimension=base.DIMENSION, ollama_client=local)

    try:
        for case in cases:
            cid = case['case_id']
            started = time.perf_counter()
            query = sanitize_text(case['complaint_narrative'])['sanitized_text']
            channels, attempts = collect_channels(query, 60, collection, dense_search)
            fused = fuse_channels(channels, int(config['rrf_k']), float(config['similarity_bonus_weight']))
            if len(fused) < 20:
                raise RuntimeError(f'{cid}: fewer than 20 unique sections at depth 60')
            final = fused[:20]
            for channel in CHANNELS:
                items = channels[channel]
                contributions.append({'case_id': cid, 'channel': channel, 'invocation': attempts[channel],
                    'title_lookup_count': attempts['title_lookup_count'] if channel == 'canonical_title' else '',
                    'candidates': len(items), 'unique_sections': len({str(x['section']) for x in items}),
                    'fusion_input_count': sum(len(v) for v in channels.values()),
                    'unique_fused_sections': len(fused), 'final_sections': len(final)})
                for rank, item in enumerate(items, 1):
                    documents.append({'case_id': cid, 'channel': channel, 'document_rank': rank,
                        'document_id': item['id'], 'section_id': str(item.get('section', '')),
                        'section_heading': item.get('title', ''), 'distance': item.get('distance'),
                        'candidate_depth': 60})
            for item in final:
                sections.append({'case_id': cid, **item,
                    'non_dense_candidates_present': bool(channels['canonical_title'] or channels['keyword'])})
                scores.append({'case_id': cid, 'section_id': item['section_id'], 'rank': item['final_rank'],
                    'standard_rrf': item['standard_rrf'], 'weighted_rrf': item['weighted_rrf'],
                    'similarity_bonus': item['similarity_bonus'], 'final_score': item['final_score']})
            ids = [r['section_id'] for r in final]
            e2 = old_e2[cid]
            comparisons.append({'case_id': cid, 'ordered_ids_equal': ids == e2,
                                'shared_sections': len(set(ids) & set(e2))})
            latencies.append({'case_id': cid, 'total_ms': round((time.perf_counter() - started) * 1000, 3),
                              'final_unique_sections': len(set(ids))})
        data = collection.get(include=['documents', 'metadatas', 'embeddings'])
        if base.record_digest(data) != base.SNAPSHOT_SHA or any(base.sha(ROOT / p) != h for p, h in hashes.items()):
            raise RuntimeError('Protected inputs changed during execution')
        write_jsonl(out / 'e4_corrected_section_rankings.jsonl', sections)
        write_jsonl(out / 'e4_document_candidate_rankings.jsonl', documents)
        write_csv(out / 'e4_channel_contribution.csv', contributions)
        write_csv(out / 'e4_rrf_score_breakdown.csv', scores)
        write_csv(out / 'e4_latency_metrics.csv', latencies)
        write_json(out / 'e4_configuration.json', {'source_config': config, 'source_config_sha256': base.sha(CONFIG),
            'snapshot': str(base.SNAPSHOT_DB), 'collection': base.COLLECTION_NAME, 'candidate_depth_per_channel': 60,
            'model': base.MODEL, 'digest': base.DIGEST, 'dimension': base.DIMENSION,
            'aggregation': 'existing diminishing weighted section RRF with configured similarity bonus',
            'channel_rank_origin': 1, 'channels': list(CHANNELS), 'previous_e4_status': 'E4_PREVIOUS_RUN_DENSE_ONLY_NOT_VALID_HYBRID'})
        manifest = {'run_id': run_id, 'status': 'EXPLORATORY_CORRECTED_E4',
            'timestamp_utc': datetime.now(timezone.utc).isoformat(), 'completed_cases': len(latencies),
            'snapshot_sha256': base.SNAPSHOT_SHA, 'model_digest': base.DIGEST, 'dimension': base.DIMENSION,
            'packet_sha256': packet_hashes, 'protected_sha256_unchanged': hashes, 'e2_comparison': comparisons,
            'previous_e4_status': 'E4_PREVIOUS_RUN_DENSE_ONLY_NOT_VALID_HYBRID',
            'external_llm_calls': 0, 'relevance_metrics': 'N/A_NO_ADJUDICATED_GOLD',
            'official_benchmark_status': 'BLOCKED',
            'cases_with_non_dense_candidates': sum(any(r['case_id'] == c['case_id'] and r['non_dense_candidates_present'] for r in sections) for c in cases)}
        (out / 'e4_run_summary.md').write_text('# Corrected exploratory E4\n\n'
            f'Completed {len(latencies)}/8 cases with 20 unique sections each.\n\n'
            'The previous Step 4C E4 is E4_PREVIOUS_RUN_DENSE_ONLY_NOT_VALID_HYBRID.\n\n'
            'Channel counts, score components, E2 comparisons and hashes are in the adjacent artifacts. '
            'No relevance metrics were computed. Official benchmark status remains BLOCKED.\n', encoding='utf-8')
        manifest['output_sha256'] = {p.name: base.sha(p) for p in out.iterdir() if p.is_file()}
        write_json(out / 'e4_manifest.json', manifest)
        print(out)
        return 0
    except Exception:
        (out / 'failure_traceback.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f'Corrected E4 stopped: {type(exc).__name__}: {exc}', file=sys.stderr)
        raise SystemExit(2)
