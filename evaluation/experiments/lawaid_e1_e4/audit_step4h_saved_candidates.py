"""Read-only counterfactual scoring of saved Step 4F candidates. No model or DB calls."""
import json
from collections import defaultdict

from evaluation.experiments.lawaid_e1_e4 import run_step4c_section_top20 as base
from evaluation.experiments.lawaid_e1_e4.run_step4h_corrected_e4 import OLD, compare
from evaluation.experiments.lawaid_e1_e4.step4f_channels import CHANNELS
from evaluation.experiments.lawaid_e1_e4.step4h_scores import fuse_source_aware


def main():
    docs = base.jsonl(OLD / 'e4_document_candidate_rankings.jsonl')
    old = base.jsonl(OLD / 'e4_corrected_section_rankings.jsonl')
    baseline = base.jsonl(base.OUT_ROOT / 'step4c_section_top20_20261230T204547990351Z'
                          / 'section_level_rankings.jsonl')
    groups = defaultdict(lambda: {ch: [] for ch in CHANNELS})
    for row in docs:
        groups[row['case_id']][row['channel']].append(row)
    results = []
    for cid, group in sorted(groups.items()):
        channels = {ch: [{'id': r['document_id'], 'section': r['section_id'],
                          'title': r['section_heading'], 'distance': r['distance']}
                         for r in sorted(group[ch], key=lambda x: x['document_rank'])]
                    for ch in CHANNELS}
        corrected = fuse_source_aware(channels)[:20]
        previous = sorted((r for r in old if r['case_id'] == cid), key=lambda x: x['final_rank'])
        e2 = sorted((r for r in baseline if r['case_id'] == cid and r['method'] == 'E2'),
                    key=lambda x: x['final_section_rank'])
        results.append({'case_id': cid,
            'old_vs_corrected': compare(cid, corrected, previous),
            'corrected_vs_e2': compare(cid, corrected, e2),
            'channel_counts': {ch: len(channels[ch]) for ch in CHANNELS},
            'final_semantic_bonus_count': sum(r['similarity_bonus'] > 0 for r in corrected),
            'final_keyword_only_zero_bonus': sum(r['candidate_sources'] == ['keyword']
                and r['similarity_bonus'] == 0 for r in corrected)})
    print(json.dumps({'status': 'saved_candidate_counterfactual_unverified_query_norms',
                      'results': results}, indent=2))


if __name__ == '__main__':
    main()
