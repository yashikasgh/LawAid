# E1–E4 experiment preparation

Official benchmark status: **BLOCKED.** Step 4 exploratory execution is **PARTIALLY COMPLETE**: E1 completed on an isolated snapshot; E2–E4 did not start because local Ollama model-list/digest verification timed out. See `evaluation/results/lawaid_e1_e4_exploratory/`.

The implementation is the existing `evaluation/run_research_experiment.py`, with the configurations in `evaluation/configs/e1_bm25.json`, `e2_dense.json`, `e3_multiquery_rrf.json`, and `e4_hybrid_rrf.json`. The exploratory runner exports a new copy named `lawaid_step4_exploratory_v1`; it does not write to the existing research collection. The copied corpus still contains unverified enrichment and is not approved for legal benchmark results.

When all human/legal gates are complete, create a separate approval manifest with documentary evidence references, approved corpus/dataset/query hashes, and a newly isolated collection. Then run:

```powershell
python -m evaluation.experiments.lawaid_e1_e4.preflight path\to\approved_manifest.json
```

Only a `READY` result permits an operator to invoke the official research runner. This preflight validates recorded statuses and evidence references; it does not authenticate signatures or decide whether a legal/privacy approval is substantively adequate. Keep each run in a new run-ID directory. The outputs under `evaluation/results/lawaid_e1_e4/` remain empty official benchmark templates; exploratory outputs are separate.

The Step 4 exploratory command is `python -m evaluation.experiments.lawaid_e1_e4.run_exploratory`. It requires a new, empty isolated target and result directory. It verifies local model digest before any dense query and exits without fallback if verification fails. The saved Step 4 run is partially complete and must not be called an official experiment.

Do not use `evaluation/run_ablations.py` as the research E1–E4 ablation harness: it calls the separate legacy generation benchmark and defaults to the offline deterministic baseline. Its existing artifacts are historical diagnostics, not this research design.
