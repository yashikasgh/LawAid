"""Post-hoc Step 4G score audit. Reads saved artifacts only, never retrieves."""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT / 'evaluation/results/lawaid_e1_e4_exploratory/step4f_corrected_e4_20261230T222650903480Z'
OUT = ROOT / 'research/STEP4G_E4_RANKING_SENSITIVITY.csv'
CHANNELS = ('dense', 'canonical_title', 'keyword')


def load(name):
    return [json.loads(line) for line in (RUN / name).read_text(encoding='utf-8').splitlines() if line.strip()]


def main():
    saved = load('e4_corrected_section_rankings.jsonl')
    docs = load('e4_document_candidate_rankings.jsonl')
    cases = sorted({r['case_id'] for r in saved})
    sensitivity, diagnostics = [], []
    for case in cases:
        candidates = [r for r in docs if r['case_id'] == case]
        original = [r for r in saved if r['case_id'] == case]
        groups = defaultdict(list)
        for channel in CHANNELS:
            for doc in sorted((r for r in candidates if r['channel'] == channel), key=lambda r: r['document_rank']):
                groups[doc['section_id']].append(doc)
        replay = []
        for sid, group in groups.items():
            ranks = {}
            for doc in group:
                ch = doc['channel']
                ranks[ch] = min(ranks.get(ch, doc['document_rank']), doc['document_rank'])
            terms = sorted((1 / (60 + rank) for rank in ranks.values()), reverse=True)
            weighted = sum(t * w for t, w in zip(terms, (1, .5, .25, .125)))
            distance = min(d['distance'] for d in group)
            bonus = .1 * max(0, 1 - distance / 2)
            replay.append({'section_id': sid, 'weighted_rrf': weighted, 'bonus': bonus, 'score': round(weighted + bonus, 6)})
        insertion_order = list(replay)
        replay.sort(key=lambda r: r['score'], reverse=True)
        original_ids = [r['section_id'] for r in original]
        replay_ids = [r['section_id'] for r in replay[:20]]
        if replay_ids != original_ids:
            raise RuntimeError(f'Full candidate replay order mismatch: {case}')
        by_id = {r['section_id']: r for r in replay}
        mismatches = []
        for row in original:
            sid = row['section_id']
            group = groups[sid]
            dense = [d['distance'] for d in group if d['channel'] == 'dense']
            best = min(d['distance'] for d in group)
            if abs(row['best_distance'] - best) > 1e-9 or abs(row['best_similarity'] - max(0, 1-best/2)) > 1e-9 or row['final_score'] != by_id[sid]['score']:
                mismatches.append(sid)
            if dense and abs(min(dense) - row['best_distance']) > 1e-9:
                diagnostics.append(('dense_vs_saved_distance_mismatch', case, sid, min(dense), row['best_distance']))
        if mismatches:
            raise RuntimeError(f'Score replay mismatch: {case} {mismatches}')
        # Match the reranker's stable insertion-order tie break for each score.
        without = sorted(insertion_order, key=lambda r: r['weighted_rrf'], reverse=True)
        new_ranks = {r['section_id']: i for i, r in enumerate(without, 1)}
        original_ranks = {r['section_id']: i for i, r in enumerate(replay, 1)}
        for row in replay:
            sid = row['section_id']
            sensitivity.append({'case_id': case, 'section_id': sid, 'original_rank': original_ranks[sid],
                'weighted_rrf_only_rank_full_pool': new_ranks[sid], 'rank_change': new_ranks[sid] - original_ranks[sid],
                'weighted_rrf': row['weighted_rrf'], 'similarity_bonus': row['bonus'],
                'original_score': row['score'], 'rrf_only_score': row['weighted_rrf'],
                'in_rrf_only_top20': new_ranks[sid] <= 20, 'in_rrf_only_top5': new_ranks[sid] <= 5,
                'in_rrf_only_top10': new_ranks[sid] <= 10})
        diagnostics.append(('case', case, 'changed', sum(new_ranks[r['section_id']] != r['final_rank'] for r in original),
            'top5_shared', len(set(original_ids[:5]) & {r['section_id'] for r in without[:5]}),
            'top10_shared', len(set(original_ids[:10]) & {r['section_id'] for r in without[:10]}),
            'top20_shared', len(set(original_ids) & {r['section_id'] for r in without[:20]})))
    with OUT.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(sensitivity[0]))
        writer.writeheader(); writer.writerows(sensitivity)
    print(json.dumps(diagnostics, indent=2))
    print('sources', Counter(tuple(r['candidate_sources']) for r in saved))
    print('distance_similarity_bonus', Counter((r['best_distance'], r['best_similarity'], r['similarity_bonus']) for r in saved))


if __name__ == '__main__':
    main()
