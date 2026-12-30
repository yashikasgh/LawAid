# Research dataset workspace

The source-backed pilot contains 11 provisional candidates in `candidate_cases.jsonl`; their gold labels remain empty and splits remain unassigned. Four held/special-review records are kept out of those candidates and both annotator packets. Intake source references and source-recorded section mentions are preserved in the local restricted mapping under `pilot_annotation/`.

Distribute only one packet at a time to each reviewer. Do not distribute the source intake, source mapping, held-case file, comparison output, or E1–E4 outputs during initial annotation. See `research/ANNOTATION_WORKFLOW.md` and `research/PILOT_ANNOTATION_READINESS.md`.

Validate the candidate file:

```powershell
venv\Scripts\python.exe -m evaluation.benchmark_dataset evaluation/datasets/candidate_cases.jsonl
```

After both submissions are locked, compare without automatic adjudication:

```powershell
venv\Scripts\python.exe -m evaluation.annotation_comparison evaluation/datasets/pilot_annotation/annotator_1.jsonl evaluation/datasets/pilot_annotation/annotator_2.jsonl --output evaluation/datasets/pilot_annotation/comparison.jsonl
```

Only a human legal adjudicator may confirm or resolve final section labels. The validator and comparison tool do not generate or repair legal annotations.
