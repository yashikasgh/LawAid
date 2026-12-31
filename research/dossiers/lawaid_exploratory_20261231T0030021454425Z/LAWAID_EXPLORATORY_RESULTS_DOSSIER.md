# LawAid exploratory retrieval results

## Scope

This dossier consolidates five saved runs and replays. It reports ranking behavior
on eight selected, judgment-derived pilot narratives. The official benchmark
remains **BLOCKED**. No adjudicated relevance labels were available. No legal
accuracy, Recall@k, MRR, nDCG, or superiority claim is supported.

The reporting unit is a unique BNS section. A top-20 list is a ranking of section
identifiers, not a set of verified legal answers. The eight cases are not a
representative sample or an approved gold benchmark.

## Experimental setting

| Item | Recorded value |
|---|---|
| Snapshot | `evaluation/data/chroma_lawaid_step4_exploratory_v1` |
| Chroma collection | `lawaid_step4_exploratory_v1` |
| Snapshot content | 536 records, 358 distinct sections |
| Logical snapshot SHA-256 | `eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e` |
| Embedding model | `nomic-embed-text:latest` via local Ollama |
| Model digest | `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f` |
| Dimension and distance | 768, squared L2 in Step 4H |
| Candidate depth | 60 documents per retrieval list in Step 4C E2–E4 and per channel in Step 4H |
| Output cutoff | 20 unique sections per case |
| Query source | Eight v2 pilot narratives; sanitized before retrieval |
| Generation | Disabled for these experiments; no LLM generation comparison |
| Production data | No production collection used for the consolidated results |

The saved manifests identify the model by tag and digest. An Ollama server
version is not recorded in the five run manifests. The Step 4H manifest reports
document norms from 0.9999994115 to 1.0000007025 and query norms within 0.000001
of unity. The distance conversion depends on that normalization.

The configured E1–E4 templates still name the earlier research collection
`lawaid_research_nomic_v1` under `evaluation/data/chroma_lawaid_research_nomic_v1`.
The Step 4C runner and Step 4H configuration explicitly select the isolated
snapshot above. The template paths alone do not identify the executed collection.
The snapshot contains enriched local text and metadata. It is distinct from the
unapproved statutory-only candidate described in the open gates report.

## Methods

| Method | Executed behavior |
|---|---|
| E1 | Reused BM25 section rankings. Unicode word tokens, lowercase, k1=1.5 and b=0.75. Scores are computed on documents and collapsed by best section document. |
| E2 | One sanitized query, explicit Ollama dense embeddings, first-ranked document per section. No RRF or bonus. |
| E3 | Original query plus at most one deterministic controlled-offence-term variant. Section-level diminishing weighted RRF, k=60, plus 0.1 times transformed best dense distance. |
| Step 4C E4 | Hybrid mode returned dense-only candidates in the saved run. The Step 4C runner used section deduplication for E4, bypassing its configured RRF. |
| Step 4H E4 | Explicit dense, canonical-title and keyword channels, with source-aware weighted section RRF and a dense-only bonus. The title channel returned zero candidates in all eight cases. |

RRF uses the best document rank for each section within a channel, with ranks
starting at 1. A term is 1/(60+r). Standard RRF sums terms. The weighted variant
sorts terms descending and applies weights 1, 0.5, 0.25, 0.125 in that order.
Only the first two weights can contribute to the Step 4I and 4J two-channel
replays. Step 4H adds 0.1 × max(0, 1 − d/2) when a measured dense distance d
exists. This conversion approximates cosine similarity for unit vectors.
The Step 4H manifest records document and query norm checks. Lexical-only
sections have null dense similarity and zero bonus. Scores are rounded to six
decimals before final sorting.

## Descriptive results

### Step 4C

All four methods have 20 unique sections for each of eight cases. E1 was reused.
E3 issued one query in four cases and two in four cases. E2 and E4 have identical
section order in the saved top 20. That E4 run does not demonstrate hybrid fusion.
Mean per-case Jaccard for E2 versus E3 is 0.751, 0.730 and 0.792 at cutoffs
5, 10 and 20 respectively. These are overlap measures without relevance labels.

### Step 4H correction

Each case returned 60 dense and 60 keyword document candidates. Across cases,
the section unions contain 505 case-section pairs, including 171 keyword-only
pairs. All 505 provenance checks passed. The final 160 results consist of
120 dense-only and 40 mixed dense/keyword pairs. No keyword-only section appears
in the final top 20 lists. All 160 final results received a positive dense bonus.
Canonical-title matching returned **zero candidates across all eight cases**.

### Step 4I scoring ablation

| Comparison | Mean J@5 | Mean J@10 | Mean J@20 |
|---|---:|---:|---:|
| A–B | 0.158 | 0.336 | 0.478 |
| A–C | 0.227 | 0.377 | 0.485 |
| A–D | 0.517 | 0.620 | 0.765 |
| B–C | 0.804 | 0.845 | 0.976 |
| B–D | 0.440 | 0.592 | 0.636 |
| C–D | 0.537 | 0.654 | 0.636 |

A reuses E2 dense rankings. B uses standard dense/keyword RRF. C uses
rank-ordered diminishing weights. D adds the 0.1 dense-only bonus. B–D share
the same saved candidate lists. A–B also changes the scoring rule and candidate
availability, so its difference cannot be attributed solely to keyword retrieval.
D reproduced the Step 4H top-20 ordering and scores for all eight cases.
The bonus changed top-20 membership more than the weighting change in this
pilot. This observation does not indicate which sections are legally relevant.

### Step 4J sensitivity

All values compare each weight with the zero-bonus ranking. Jaccard is computed
per case and then averaged. Kendall τ uses ordinal ranks for shared top-20
sections only and is conditional on membership overlap.

| Weight | Mean J@5 | Mean J@10 | Mean J@20 | Median J@20 | Mean τ |
|---:|---:|---:|---:|---:|---:|
| 0.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 0.025 | 0.833 | 0.761 | 0.652 | 0.667 | 0.949 |
| 0.050 | 0.631 | 0.726 | 0.652 | 0.667 | 0.877 |
| 0.075 | 0.601 | 0.726 | 0.652 | 0.667 | 0.825 |
| 0.100 | 0.537 | 0.654 | 0.636 | 0.633 | 0.744 |
| 0.150 | 0.421 | 0.578 | 0.636 | 0.633 | 0.612 |
| 0.200 | 0.421 | 0.531 | 0.628 | 0.600 | 0.564 |

The zero and 0.100 configurations reproduced their reference rankings. All
3,535 section-weight score validations passed. Increasing the bonus changed
ordering among shared results and top-five membership. The top-20 overlap
changed less across nonzero weights. No weight is established as optimal.

### Timing

| Measurement | Mean ms | Median ms | Scope |
|---|---:|---:|---|
| Step 4C E1 | 143.298 | 145.601 | Historical reused BM25 timing |
| Step 4C E2 | 288.678 | 278.786 | Recorded per-case retrieval workflow |
| Step 4C E3 | 328.708 | 298.284 | Recorded workflow, one or two calls |
| Step 4C E4 | 288.157 | 270.819 | Historical dense-only E4 workflow |
| Step 4H E4 | 2029.407 | 1665.636 | End-to-end case time including checks and fusion |
| Step 4I A | 0.072 | 0.057 | In-memory baseline selection |
| Step 4I B | 0.677 | 0.580 | In-memory scoring |
| Step 4I C | 0.558 | 0.526 | In-memory scoring |
| Step 4I D | 0.728 | 0.637 | In-memory scoring |

Means and medians use eight recorded per-case values. Step 4I does not measure
new retrieval. Step 4H includes model verification, query embedding, additional
raw-distance checks, channel processing and scoring. Its total is not an
isolated embedding or retrieval latency. These single-pass measurements do not
support a controlled speed comparison or a deployment throughput claim.

## Interpretation and limits

The results demonstrate sensitivity of this implementation to its score
components on the saved pilot candidates. They do not establish legal relevance,
statistical superiority, generalization, or a preferred production weight.
The pilot is small, selected and judgment-derived. The corpus includes unverified
enrichment, and the original FIRs were not separately obtained. Human legal,
privacy and institutional approvals and adjudicated labels remain outstanding.
See the lineage and open gates documents before using these tables in a paper.

The accompanying `LAWAID_RESULTS_TABLES.csv` contains long-form tables with
the aggregation, unit, case count and source artifact for each value. Source
paths are relative to `evaluation/results/lawaid_e1_e4_exploratory/`. The
CSV includes mean and median values where applicable. Step 4C Jaccard values
were calculated from the saved section rankings. Step 4I and 4J aggregates
use the saved overlap and stability tables.
