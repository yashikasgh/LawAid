"""Exploratory scoring replay over pinned saved candidates. No DB or model access."""
from __future__ import annotations

import csv
import hashlib
import itertools
import json
import math
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / 'evaluation/results/lawaid_e1_e4_exploratory'
H = RESULTS / 'step4h_corrected_e4_20261230T234523872873Z'
C = RESULTS / 'step4c_section_top20_20261230T204547990351Z'
H_MANIFEST_SHA = '2ed1f366829fbca14b93a4038e7506c0a033254efbb23ba09e17e10289a4e717'
C_RANK_SHA = '657b6cf5c2fc45fcd0084f10100985b78ef94fc6738ca99d9b03e02ef05008f9'
C_TIME_SHA = '230f85c2abe145c9092f4e4e9bb9db1611bfedc07bdbdd6e720795cea65ed57c'
CASES = ('PILOT-001', 'PILOT-002', 'PILOT-003', 'PILOT-004',
         'PILOT-006', 'PILOT-008', 'PILOT-010', 'PILOT-011')
CHANNELS = ('dense', 'keyword')
K = 60
METHODS = ('A', 'B', 'C', 'D')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines() if line.strip()]


def pool_hash(rows):
    data = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(data).hexdigest()


def group_pool(rows):
    """Keep original document ranks, including positions occupied by duplicate sections."""
    grouped = {ch: [] for ch in CHANNELS}
    for row in rows:
        ch = row['channel']
        if ch == 'canonical_title':
            raise ValueError('Unexpected title candidates in this two-channel study')
        if ch not in grouped:
            raise ValueError('Unknown channel')
        grouped[ch].append(row)
    sections = {}
    for ch in CHANNELS:
        seen = set()
        for row in sorted(grouped[ch], key=lambda r: r['document_rank']):
            rank = row['document_rank']
            if rank in seen or rank < 1:
                raise ValueError('Invalid document ranks')
            seen.add(rank)
            sid = str(row['section_id']).strip()
            if not sid:
                raise ValueError('Missing section ID')
            sec = sections.setdefault(sid, {'section_id': sid, 'section_heading': row['section_heading'],
                                           'channel_ranks': {}, 'dense_distance': None})
            sec['channel_ranks'].setdefault(ch, rank)
            if ch == 'dense':
                d = row['dense_distance']
                if d is None or not math.isfinite(float(d)) or float(d) < 0:
                    raise ValueError('Invalid measured dense distance')
                if row['channel_distance'] != d:
                    raise ValueError('Dense distance provenance mismatch')
                old = sec['dense_distance']
                sec['dense_distance'] = float(d) if old is None else min(old, float(d))
            elif row.get('dense_distance') is not None:
                raise ValueError('Keyword row must not have a dense distance')
        if seen != set(range(1, len(seen) + 1)):
            raise ValueError('Non-contiguous document ranks')
    return sections


def score_pool(sections, method):
    if method not in ('B', 'C', 'D'):
        raise ValueError('Expected B, C or D')
    scored = []
    for sec in sections.values():
        ranks = sec['channel_ranks']
        terms = sorted(((ch, 1 / (K + rank)) for ch, rank in ranks.items()),
                       key=lambda pair: pair[1], reverse=True)
        weights = (1.0, 1.0) if method == 'B' else (1.0, .5)
        components = {ch: 0.0 for ch in CHANNELS}
        for (ch, term), weight in zip(terms, weights):
            components[ch] = term * weight
        rrf = sum(term * weight for (_, term), weight in zip(terms, weights))
        distance = sec['dense_distance']
        similarity = None if distance is None else max(0.0, 1.0 - distance / 2.0)
        bonus = .1 * similarity if method == 'D' and similarity is not None else 0.0
        scored.append({**sec, 'method': method, 'rrf_components': components, 'rrf_total': rrf,
                       'dense_similarity': similarity, 'similarity_bonus': bonus,
                       'final_score': round(rrf + bonus, 6)})
    # Stable sort preserves the original dense-then-keyword section insertion order on ties.
    scored.sort(key=lambda r: r['final_score'], reverse=True)
    return [{**r, 'rank': i} for i, r in enumerate(scored, 1)]


def overlap(left, right, k):
    a = {r['section_id'] for r in left[:k]}
    b = {r['section_id'] for r in right[:k]}
    return {'shared': len(a & b), 'jaccard': len(a & b) / len(a | b) if a or b else None}


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + '\n', encoding='utf-8')


def write_jsonl(path, rows):
    path.write_text(''.join(json.dumps(r, ensure_ascii=False, allow_nan=False) + '\n' for r in rows),
                    encoding='utf-8')


def write_csv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    if sha(H / 'e4_manifest.json') != H_MANIFEST_SHA:
        raise ValueError('Step 4H manifest hash mismatch')
    manifest = json.loads((H / 'e4_manifest.json').read_text(encoding='utf-8-sig'))
    inputs = {}
    for name, digest in manifest['output_sha256'].items():
        if sha(H / name) != digest:
            raise ValueError(f'Step 4H artifact hash mismatch: {name}')
        inputs[f'{H.name}/{name}'] = digest
    for path, expected in ((C / 'section_level_rankings.jsonl', C_RANK_SHA),
                           (C / 'latency_metrics.csv', C_TIME_SHA)):
        if sha(path) != expected:
            raise ValueError(f'Step 4C artifact hash mismatch: {path.name}')
        inputs[f'{C.name}/{path.name}'] = expected
    if (manifest['completed_cases'] != 8 or manifest['dimension'] != 768
            or manifest['model_digest'] != '0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f'
            or manifest['snapshot_sha256'] != 'eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e'):
        raise ValueError('Unexpected Step 4H identity')
    config = json.loads((H / 'e4_configuration.json').read_text(encoding='utf-8-sig'))
    if (config['rrf_k'], config['rank_origin'], config['bonus_weight'], config['depth_per_channel']) != (60, 1, .1, 60):
        raise ValueError('Unexpected Step 4H scoring configuration')
    docs = jsonl(H / 'e4_document_candidate_rankings.jsonl')
    saved_d = jsonl(H / 'e4_corrected_section_rankings.jsonl')
    old_e2 = [r for r in jsonl(C / 'section_level_rankings.jsonl') if r['method'] == 'E2']
    with (C / 'latency_metrics.csv').open(encoding='utf-8-sig', newline='') as f:
        e2_times = {r['case_id']: float(r['total_latency_ms']) for r in csv.DictReader(f) if r['method'] == 'E2'}
    with (H / 'e4_latency_metrics.csv').open(encoding='utf-8-sig', newline='') as f:
        h_times = {r['case_id']: float(r['total_ms']) for r in csv.DictReader(f)}
    for rows in (docs, saved_d, old_e2):
        if {r['case_id'] for r in rows} != set(CASES):
            raise ValueError('Unexpected case set')
    rankings = {m: [] for m in METHODS}
    parity, breakdown, timing, overlaps, movements = [], [], [], [], []
    for cid in CASES:
        case_docs = [r for r in docs if r['case_id'] == cid]
        sections = group_pool(case_docs)
        counts = {ch: sum(r['channel'] == ch for r in case_docs) for ch in CHANNELS}
        if counts != {'dense': 60, 'keyword': 60}:
            raise ValueError(f'{cid}: unexpected candidate depth')
        fingerprint = pool_hash(case_docs)
        method_hashes = {}
        start = time.perf_counter_ns()
        baseline = sorted((r for r in old_e2 if r['case_id'] == cid), key=lambda r: r['final_section_rank'])
        a = [{'case_id': cid, 'method': 'A', 'section_id': r['section_id'],
              'section_heading': r['section_heading'], 'rank': r['final_section_rank'],
              'raw_dense_distance': r['original_distance'], 'document_id': r['original_document_id']}
             for r in baseline]
        elapsed = (time.perf_counter_ns() - start) / 1e6
        if len(a) != 20 or len({r['section_id'] for r in a}) != 20:
            raise ValueError(f'{cid}: invalid E2 baseline')
        dense_order = [s['section_id'] for s in sorted(
            (s for s in sections.values() if 'dense' in s['channel_ranks']),
            key=lambda s: s['channel_ranks']['dense'])][:20]
        if dense_order != [r['section_id'] for r in a]:
            raise ValueError(f'{cid}: E2 and Step 4H dense section ordering differ')
        rankings['A'].extend(a)
        timing.append({'case_id': cid, 'method': 'A', 'replay_ms': elapsed,
                       'historical_retrieval_ms': e2_times[cid],
                       'historical_timing_scope': 'Step 4C E2 total; reused'})
        for method in ('B', 'C', 'D'):
            method_hashes[method] = pool_hash(case_docs)
            start = time.perf_counter_ns()
            scored = score_pool(sections, method)
            elapsed = (time.perf_counter_ns() - start) / 1e6
            if len(scored) < 20:
                raise ValueError(f'{cid}: fewer than 20 unique sections')
            if method == 'D':
                reference = sorted((r for r in saved_d if r['case_id'] == cid), key=lambda r: r['final_rank'])
                if len(reference) != 20:
                    raise ValueError(f'{cid}: incomplete Step 4H reference')
                for row, ref in zip(scored[:20], reference):
                    if (row['section_id'] != ref['section_id']
                            or row['final_score'] != ref['final_score']
                            or abs(row['rrf_total'] - ref['weighted_rrf']) > 1e-12
                            or row['dense_distance'] != ref['dense_distance']
                            or abs(row['similarity_bonus'] - ref['similarity_bonus']) > 1e-12):
                        raise ValueError(f'{cid}: D does not reproduce Step 4H')
            rankings[method].extend({'case_id': cid, **r} for r in scored[:20])
            for row in scored:
                breakdown.append({'case_id': cid, 'method': method, 'section_id': row['section_id'],
                    'rank': row['rank'], 'dense_rank': row['channel_ranks'].get('dense'),
                    'keyword_rank': row['channel_ranks'].get('keyword'), 'dense_distance': row['dense_distance'],
                    'dense_similarity': row['dense_similarity'], 'dense_rrf': row['rrf_components']['dense'],
                    'keyword_rrf': row['rrf_components']['keyword'], 'rrf_total': row['rrf_total'],
                    'similarity_bonus': row['similarity_bonus'], 'final_score': row['final_score']})
            timing.append({'case_id': cid, 'method': method, 'replay_ms': elapsed,
                           'historical_retrieval_ms': h_times[cid] if method == 'D' else None,
                           'historical_timing_scope': 'Step 4H end-to-end; includes checks' if method == 'D'
                           else 'N/A no separate retrieval'})
        if len(set(method_hashes.values())) != 1:
            raise ValueError('Candidate parity failure')
        parity.append({'case_id': cid, 'candidate_sha256_B': method_hashes['B'],
            'candidate_sha256_C': method_hashes['C'], 'candidate_sha256_D': method_hashes['D'],
            'dense_documents': counts['dense'], 'keyword_documents': counts['keyword'],
            'union_sections': len(sections), 'keyword_only_sections': sum(s['dense_distance'] is None for s in sections.values()),
            'dense_E2_top20_order_equal': True, 'D_reproduces_step4h': True})
    for cid in CASES:
        for left, right in itertools.combinations(METHODS, 2):
            a = [r for r in rankings[left] if r['case_id'] == cid]
            b = [r for r in rankings[right] if r['case_id'] == cid]
            item = {'case_id': cid, 'left': left, 'right': right}
            for k in (5, 10, 20):
                ov = overlap(a, b, k)
                item.update({f'shared_{k}': ov['shared'], f'jaccard_{k}': ov['jaccard']})
            overlaps.append(item)
            ar = {r['section_id']: r['rank'] for r in a}
            br = {r['section_id']: r['rank'] for r in b}
            for sid in sorted(ar.keys() | br.keys()):
                movements.append({'case_id': cid, 'left': left, 'right': right, 'section_id': sid,
                    'left_rank': ar.get(sid), 'right_rank': br.get(sid),
                    'rank_change': br[sid] - ar[sid] if sid in ar and sid in br else None,
                    'status': 'shared' if sid in ar and sid in br else 'added' if sid in br else 'removed'})
    run_id = datetime.now(timezone.utc).strftime('step4i_scoring_ablation_%Y%m%dT%H%M%S%fZ')
    out = RESULTS / run_id
    out.mkdir(exist_ok=False)
    for method in METHODS:
        write_jsonl(out / f'rankings_{method}.jsonl', rankings[method])
    write_json(out / 'candidate_parity.json', parity)
    write_csv(out / 'score_breakdown.csv', breakdown)
    write_csv(out / 'execution_times.csv', timing)
    write_csv(out / 'overlap_comparisons.csv', overlaps)
    write_csv(out / 'rank_movements.csv', movements)
    summary = []
    for left, right in itertools.combinations(METHODS, 2):
        pairs = [r for r in overlaps if r['left'] == left and r['right'] == right]
        summary.append(f'| {left}–{right} | ' + ' | '.join(
            f"{sum(r[f'jaccard_{k}'] for r in pairs)/len(pairs):.3f}" for k in (5, 10, 20)) + ' |')
    (out / 'summary.md').write_text('# Step 4I exploratory scoring replay\n\n'
        'Eight cases. B–D share the exact saved Step 4H candidate lists. D reproduced all saved top-20 rankings and scores. '
        'A reuses Step 4C E2; its top-20 section order matches the saved dense list.\n\n'
        '| Pair | Mean Jaccard 5 | Mean Jaccard 10 | Mean Jaccard 20 |\n|---|---:|---:|---:|\n'
        + '\n'.join(summary) + '\n\n'
        'Overlaps describe ranking changes only. A–B changes both candidate availability and fusion scoring. '
        'B–C isolates diminishing weights, C–D isolates the dense bonus. '
        'Replay timings are single-pass in-memory scoring or baseline selection. Historical retrieval timings '
        'have different scopes and cannot establish comparative latency. No relevance metrics were computed. '
        'Official benchmark BLOCKED.\n', encoding='utf-8')
    write_json(out / 'ablation_manifest.json', {'run_id': run_id, 'status': 'EXPLORATORY_REPLAY',
        'timestamp_utc': datetime.now(timezone.utc).isoformat(), 'cases': list(CASES),
        'model': config['model'], 'model_digest': manifest['model_digest'], 'dimension': manifest['dimension'],
        'snapshot_record_sha256': manifest['snapshot_sha256'], 'candidate_depth_per_channel': 60,
        'rrf_k': K, 'rank_origin': 1, 'weighted_rank_weights': [1.0, .5],
        'bonus_weight_D': .1, 'bonus': 'max(0,1-squared_l2/2) only for measured dense sections',
        'methods': {'A': 'reused E2 dense top 20', 'B': 'standard RRF',
                    'C': 'rank-ordered diminishing RRF', 'D': 'C plus dense-only bonus'},
        'rounding': 'B-D round final score to 6 decimals before stable sort',
        'input_sha256': {f'{H.name}/e4_manifest.json': H_MANIFEST_SHA, **inputs},
        'output_sha256': {p.name: sha(p) for p in out.iterdir() if p.is_file()},
        'official_benchmark_status': 'BLOCKED', 'relevance_metrics': 'N/A_NO_ADJUDICATED_GOLD',
        'new_retrieval_calls': 0})
    print(out)


if __name__ == '__main__':
    main()
