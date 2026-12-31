# Step 4H corrected E4 score validation

## Status

The research-only correction and synthetic tests are prepared. Live E4 execution
is pending on the user's Windows machine. No live model verification or retrieval
was performed in this environment. Official benchmark status remains **BLOCKED**.
No relevance metrics or legal labels were used.

## Cause and correction

Step 4F passed dense, title and keyword distances to the shared section reranker.
That reranker takes the minimum across sources and transforms it into similarity.
The keyword floor of 0.12 therefore yielded 0.94 similarity and a 0.094 bonus.
The Step 4G audit found 158 of 160 final results affected, including 43 mixed-source
results whose measured dense distances were displaced.

The research-only `step4h_scores.py` function `fuse_source_aware` records
best rank per section and channel, and the minimum measured distance from the
dense channel alone. Lexical-only sections receive null dense/best distance and
similarity, with zero bonus. Mixed sections retain all channel ranks. The existing
rank-weight sequence 1, 0.5, 0.25, 0.125 and k=60 are retained. The final score
is rounded to six decimals after adding 0.1 times measured dense similarity.
The shared reranker's mixed similarity fields are discarded.

The conversion is max(0, 1 - squared_L2/2). This is a cosine-derived value only
for unit vectors, up to numerical error. The snapshot manifest records L2.
The runner checks the active collection configuration, all stored vector norms
and each actual query vector's norm within 1e-4. It fails on incompatible norms
or missing dense distances. The dense path also compares returned distances
against a second raw Chroma query using the same vector. This extra query adds
to measured latency. Historical query vectors were not saved.

## Offline sensitivity

The following is a **counterfactual replay**, not a new retrieval run. It uses
the saved Step 4F candidate pool and assumes unit query vectors, which cannot
be established for that historical run. The table reports shared top-5 and
top-10 counts and top-20 Jaccard. The final column is the number of replayed
top-20 sections receiving a positive semantic bonus.

| Case | Old shared 5 | Old shared 10 | Old Jaccard 20 | E2 shared 5 | E2 shared 10 | E2 Jaccard 20 | Bonus count |
|---|---:|---:|---:|---:|---:|---:|---:|
| 001 | 3 | 4 | .176 | 2 | 8 | .818 | 20 |
| 002 | 2 | 4 | .143 | 4 | 7 | .667 | 20 |
| 003 | 2 | 6 | .290 | 3 | 7 | .600 | 20 |
| 004 | 0 | 1 | .053 | 5 | 9 | .818 | 20 |
| 006 | 3 | 3 | .081 | 2 | 7 | .905 | 20 |
| 008 | 4 | 6 | .212 | 1 | 6 | .739 | 20 |
| 010 | 1 | 1 | .111 | 5 | 10 | .905 | 20 |
| 011 | 3 | 5 | .176 | 3 | 6 | .667 | 20 |

Each saved case has 60 dense and 60 keyword candidates, with zero canonical-title
candidates. The replay has 160 dense-supported positive bonuses and zero
keyword-only final sections. These counts are conditional on the saved pool and
are not live execution results. The read-only command below also prints per-section
rank changes, additions, removals and substantial moves (absolute shift >= 5).

```powershell
$env:PYTHONPATH = (Get-Location).Path
.\ai\venv\Scripts\python.exe -m evaluation.experiments.lawaid_e1_e4.audit_step4h_saved_candidates
```

## Implementation and tests

- `evaluation/experiments/lawaid_e1_e4/step4h_scores.py` provides source-aware
  scoring and unit-vector validation.
- `run_step4h_corrected_e4.py` verifies pinned inputs, checks local model identity,
  runs only E4 and writes a new timestamped directory with provenance, channel
  counts, score components, E2 comparisons, latency and output hashes.
- `run_step4h_corrected_e4_local.ps1` checks the local API and invokes the runner.
- `evaluation/tests/test_step4h_scores.py` covers source provenance, weighted
  fusion, duplicate sections, missing values, unit vectors and historical hashes.
- The focused Step 4H and existing Step 4F tests passed together. Python compilation
  and PowerShell parsing passed. No live embedding or retrieval was run here.

## Local execution

From the repository root, with the pinned model available on 127.0.0.1:11434, run

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\evaluation\experiments\lawaid_e1_e4\run_step4h_corrected_e4_local.ps1
```

Successful output is under
`evaluation/results/lawaid_e1_e4_exploratory/step4h_corrected_e4_<timestamp>/`.
The manifest hashes output files other than itself. Live digest, dimension, channel
counts, validation results and latency remain unverified until that run succeeds.
The pinned digest is
`0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`.
No Step 5 ablations were run. The enriched corpus and unadjudicated pilot do not
support an official benchmark or a legal-accuracy claim.
