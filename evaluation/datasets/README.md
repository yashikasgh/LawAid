# Research dataset workspace

This directory contains only an annotation template and empty candidate/development/locked-test files. No source-backed complaint cases or human-adjudicated labels have been added. The existing 30-case `evaluation/ground_truth.json` pilot is separate and is not eligible for this benchmark without case-level traceable provenance and independent legal review.

Read `research/DATASET_ANNOTATION_GUIDELINES.md`, `research/ANNOTATION_WORKFLOW.md`, and `research/DATASET_COLLECTION_REPORT.md` before sourcing cases. `source_manifest.json` records searched repository materials and exclusions. Follow group-level source/family splitting and keep the locked test file access-controlled after population.

Validate an annotation file with:

```powershell
venv\Scripts\python.exe -m evaluation.benchmark_dataset evaluation/datasets/candidate_cases.jsonl
venv\Scripts\python.exe -m evaluation.benchmark_dataset evaluation/datasets/development.jsonl --require-adjudicated
venv\Scripts\python.exe -m evaluation.benchmark_dataset evaluation/datasets/development.jsonl --check-splits evaluation/datasets/development.jsonl evaluation/datasets/locked_test.jsonl
```

The validator does not create or repair labels. See `research/DATASET_QUALITY_REPORT.md` for checks it can and cannot establish.
