# Step 4B Partial Run Failure Diagnosis

Run inspected: `step4b_20261230T202830007972Z`  
Run interval: `2026-12-30T20:28:31.315963+00:00` to `2026-12-30T20:28:40.029352+00:00`  
Classification: exploratory retrieval diagnostics only. No labels or accuracy metrics were used.

## Finding

The reported E2 `1/8`, E3 `4/8`, and E4 `1/8` counts are counts of cases whose final **unique section list reached 20**, not counts of retrieval calls that ran successfully. All 24 case-method rows exist. Every row has at least one successful retrieval call, each retrieval call returned 20 document candidates, and the recorded retrieval diagnostic has `vector_status=ollama_embeddings_active`, query dimension 768, and an empty `errors` list. The manifest-level `failures` list is empty.

The shortfall is caused by collapsing the 20 document/clause candidates to unique parent section IDs. Repeated clause records share the same section, leaving 10–19 unique sections for the affected rows. E3 unions results over one or two deterministic query variants, but some unions still yield fewer than 20 unique sections. The run completed normally; there is no evidence here of Ollama timeout, embedding API failure, malformed query, retrieval exception, RRF exception, unexpected response format, or process termination.

## Case-wise completion matrix

`Complete` means the artifact has 20 unique final section IDs (`top20_complete=true`). `Short` means retrieval completed but the final list has fewer than 20 unique section IDs. Counts are `raw document candidates → unique final sections`.

| Case | E2 dense | E3 multi-query + RRF | E4 hybrid + RRF |
|---|---|---|---|
| PILOT-001 | Short, 20 → 15 | Short, 20 → 15 | Short, 20 → 15 |
| PILOT-002 | Short, 20 → 10 | Short, 40 → 19 | Short, 20 → 10 |
| PILOT-003 | Short, 20 → 16 | Short, 20 → 16 | Short, 20 → 16 |
| PILOT-004 | Short, 20 → 15 | **Complete, 40 → 20** | Short, 20 → 15 |
| PILOT-006 | Short, 20 → 19 | Short, 20 → 19 | Short, 20 → 19 |
| PILOT-008 | **Complete, 20 → 20** | **Complete, 20 → 20** | **Complete, 20 → 20** |
| PILOT-010 | Short, 20 → 18 | **Complete, 40 → 20** | Short, 20 → 18 |
| PILOT-011 | Short, 20 → 15 | **Complete, 40 → 20** | Short, 20 → 15 |

Successful complete case-method combinations: E2 `PILOT-008`; E3 `PILOT-004`, `PILOT-008`, `PILOT-010`, `PILOT-011`; E4 `PILOT-008`.

Incomplete top-20 combinations: E2 `PILOT-001`, `PILOT-002`, `PILOT-003`, `PILOT-004`, `PILOT-006`, `PILOT-010`, `PILOT-011`; E3 `PILOT-001`, `PILOT-002`, `PILOT-003`, `PILOT-006`; E4 `PILOT-001`, `PILOT-002`, `PILOT-003`, `PILOT-004`, `PILOT-006`, `PILOT-010`, `PILOT-011`.

## Exact recorded errors and causes

There is no exception string for any incomplete row. The exact row status is `completed_fewer_than_20_sections`; `error_type` is absent, the individual-query `diagnostics.errors` value is `[]`, and the run manifest `failures` value is `[]`.

| Method | Incomplete cases | Exact recorded status | Exception/error record |
|---|---|---|---|
| E2 | PILOT-001, PILOT-002, PILOT-003, PILOT-004, PILOT-006, PILOT-010, PILOT-011 | `completed_fewer_than_20_sections` | None recorded; each made one query call with 20 candidates and `errors=[]`. |
| E3 | PILOT-001, PILOT-002, PILOT-003, PILOT-006 | `completed_fewer_than_20_sections` | None recorded; each made one or two query calls, each with 20 candidates and `errors=[]`. |
| E4 | PILOT-001, PILOT-002, PILOT-003, PILOT-004, PILOT-006, PILOT-010, PILOT-011 | `completed_fewer_than_20_sections` | None recorded; each made one query call with 20 candidates and `errors=[]`. |

The cause category is **result cardinality after section-level deduplication**, rather than an exception or service failure. In particular, 20 retrieved clause/document records do not guarantee 20 unique BNS section IDs. This is a top-20 unique-section completion shortfall; the artifacts do not show a malfunction in Ollama or RRF.

## Ranking validity and completeness

- Each retrieval call recorded 20 raw document candidates. No row has a retrieval diagnostic error.
- The six complete rows (one E2, four E3, one E4) each contain 20 final section rows. Their final ranks are sequential and their section IDs are unique. They are structurally complete top-20 outputs, not evidence of legal relevance or accuracy.
- The 18 short rows contain 10–19 unique sections after section-level deduplication and are correctly marked `top20_complete=false`.
- E2 final rows retain `distance`; the `score` field is null because the dense result exposes distance rather than a generic score. Raw E2 rankings retain the measured distance for each candidate. This is a serialization-field limitation, not a retrieval exception.
- E3/E4 final rows include RRF and similarity-bonus components. The configured run used RRF `k=60` and similarity bonus weight `0.1` for E3/E4; E2 had no RRF.

## Output integrity / overwrite check

The run directory contains the three JSONL ranking files, query variants, latency CSV, experiment configuration, and manifest. Each output hash listed in `step4b_manifest.json` matches the current file:

| File | SHA-256 |
|---|---|
| `query_variants.jsonl` | `3b7494e50fad4398a903f0b314a19453ac3a859aa4cc5d950ce3d0f6d3c280ca` |
| `e2_dense_rankings.jsonl` | `c505e640d0b47fda5a29931574cdf6aa31d689ca93376014c40c5fa93882d621` |
| `e3_multiquery_rrf_rankings.jsonl` | `5f5c2747faf8a9de007c3983d8f70ce746f4b6c1d1c99bc3336aae8ba1f3634f` |
| `e4_hybrid_rrf_rankings.jsonl` | `a3c0b3e1a9e81270652af4ede122fd0189330fc5601b7ea1217cbaf411ba5b95` |
| `latency_metrics.csv` | `3b505d1b36e8de607e755a7be5d5c32a12382ebe9594d2421cde9d7942d000b7` |
| `experiment_configuration.json` | `b00dcdda996eb9e764036d57c56487a3da34f17b5a43fe9f2d3d9919c42de629` |

Each ranking file has exactly eight JSONL rows. No evidence of truncation or overwrite was found: the recorded hashes match, row counts are complete, and the run directory is timestamp-specific. The E1 ranking, prior latency file, and prior manifest hashes are recorded unchanged in this run manifest. This is an artifact-state check, not filesystem history proof.

## Safest resume approach

Do not run `run_step4b_local.ps1` as it currently stands: it runs the full E2/E3/E4 matrix into a new directory and has no case-method skip selector. Do not rerun the incomplete rows by changing or replacing files in this run directory.

The safe resume is a **new, additive, filtered run directory** whose runner:

1. Reads these ranking files without modifying them.
2. Skips any case-method whose row has `top20_complete=true` (six combinations listed above).
3. Runs only the 18 incomplete combinations listed above against the same isolated snapshot, same digest, and same configs/query generation.
4. Writes new per-method resume JSONL files and a resume manifest, preserving this run and E1 byte-for-byte.
5. Records actual unique-section counts and whether fewer than 20 remain after retrieval; it must not pad or fabricate sections.

No existing command implements this selective behavior. Therefore there is **no safe resume command to run yet**. Add a filtered resume option/helper first, then invoke that new command from the repository root. The existing launcher must not be used for this selective retry. No retrieval was executed during this diagnosis.

## Scope and gate

The manifest records model digest `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`, dimension 768, snapshot content hash `eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e`, zero external LLM calls, no gold labels, and no accuracy metrics. Official benchmark status remains `BLOCKED`.
