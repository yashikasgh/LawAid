# Exploratory retrieval diagnostics

This is an engineering smoke comparison, not a legal benchmark. All legal accuracy metrics are `N/A_NO_ADJUDICATED_GOLD`.

- Snapshot: lawaid_step4_exploratory_v1 (536 records; 358 section IDs).
- Snapshot record-content SHA-256: `eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e`.
- Original collection unchanged by count/content hash: `True`.
- Local model check: `unavailable`; no model fallback is allowed.
- E1–E4 completion statuses: `{"E1": ["completed"], "E2": ["not_run_model_digest_verification_failed"], "E3": ["not_run_model_digest_verification_failed"], "E4": ["not_run_model_digest_verification_failed"]}`.

## Corpus content audit

The exported documents contain the phrase Schedule I in 536 of 536 records; the word ‘punishment’ in 474 and ‘penalty’ in 9. Metadata contains `bailable` and `cognizable` keys on 536 and 536 records. Text/metadata provenance for derived summaries remains unverified.

## Ranking and timing

Only completed E1 rows can be described. E2/E3/E4 rankings and overlaps are N/A when the exact local model digest cannot be verified. No provision is called correct, relevant, applicable, or a winner. Latencies are single-pass local observations; cold-start was not isolated.

E3 deterministic query variants were prepared for 8 cases; these are lexical rule-based expansions, not labels. Their exact query strings are in the access-restricted `query_variants.jsonl`.

## Failure and gate

E2/E3/E4 stop before dense retrieval if local Ollama model-list verification fails or the digest differs. E4 does not fall back to keyword-only output under strict research mode. The official benchmark gate remains BLOCKED.
