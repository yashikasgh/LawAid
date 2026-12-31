# Step 2G — Git Baseline Snapshot

Read-only snapshot captured at the start of Step 2G with `git status --short`. The worktree already had staged, unstaged, and untracked changes. Nothing was reset, stashed, reverted, committed, or pushed during Step 2G.

## Existing staged or staged-plus-unstaged changes

The status codes below are the exact categories shown by Git at task start; `AM` means staged add plus unstaged modification, and `MM` means staged and unstaged modification.

- Modified (`M `): `.gitignore`; `evaluation/annotation_comparison.py`; `evaluation/datasets/README.md`; `evaluation/datasets/candidate_cases.jsonl`; `evaluation/datasets/pilot_annotation/adjudication_template.jsonl`; `evaluation/datasets/pilot_annotation/annotator_1.jsonl`; `evaluation/datasets/pilot_annotation/annotator_2.jsonl`; `evaluation/datasets/schema.json`; `evaluation/datasets/source_manifest.json`; `evaluation/datasets/template.jsonl`; `evaluation/tests/test_annotation_comparison.py`; `evaluation/tests/test_blinded_pilot_packets.py`; `research/DATASET_CARD.md`; `research/DATASET_COLLECTION_REPORT.md`; `research/DATASET_QUALITY_REPORT.md`.
- Staged additions (`A `): `evaluation/datasets/pilot_annotation/annotator_1_v2.jsonl`; `evaluation/datasets/pilot_annotation/annotator_2_v2.jsonl`; `evaluation/tests/test_pilot_annotation_schema.py`; `evaluation/tests/test_step3h_packets.py`; `research/BNS_AMENDMENT_STATUS_REGISTER.md`; `research/BNS_CORPUS_REPRODUCIBILITY.md`; `research/BNS_OFFICIAL_SOURCE_VERIFICATION_AUDIT.md`; `research/BNS_SECTION_RECONCILIATION.csv`; `research/BNS_STEP2B_ISSUE_REGISTER.md`; `research/BNS_STEPC_AMENDMENT_LIFECYCLE_MATRIX.csv`; `research/BNS_STEPC_OFFICIAL_SOURCE_ACQUISITION_REPORT.md`; `research/BNS_STEPC_PARSER_REPRODUCIBILITY.md`; `research/BNS_STEPC_SECTION_RECONCILIATION.csv`; `research/BNS_STEPC_STATUTORY_BASELINE_DECISION.md`; `research/BNS_STEPC_UNRESOLVED_BLOCKERS.md`; `research/PILOT_ANNOTATION_SCHEMA.json`; `research/PILOT_ANNOTATION_TEMPLATE_EXAMPLE.json`; `research/PILOT_CASE_ISSUE_REGISTER.csv`; `research/PILOT_CORRECTION_LOG.md`; `research/PILOT_FINAL_PRIVACY_REIDENTIFICATION_AUDIT.md`; `research/PILOT_INDEPENDENT_ANNOTATION_PROTOCOL.md`; `research/PILOT_INTER_ANNOTATOR_AGREEMENT_PLAN.md`; `research/PILOT_LEGAL_ANNOTATION_CODEBOOK.md`; `research/PILOT_NARRATIVE_FIDELITY_AUDIT.md`; `research/PILOT_NARRATIVE_FIDELITY_AUDIT_STEP3H.md`; `research/PILOT_PRIVACY_AUDIT.md`; `research/PILOT_PRIVACY_TRANSFORMATION_DECISION_MATRIX.md`; `research/PILOT_PROPOSED_CORRECTIONS.md`; `research/PILOT_REVIEWER_APPROVAL_CHECKLIST.md`; `research/PILOT_REVIEWER_INSTRUCTIONS.md`; `research/PILOT_STEP3H_TRANSFORMATION_LOG.md`; `research/PILOT_STEP3I_DEPENDENCY_REGISTER.md`.
- Staged add plus unstaged modification (`AM`): `research/BNS_CORPUS_PROVENANCE_MANIFEST.json`.
- Staged modification plus unstaged modification (`MM`): `research/PILOT_ANNOTATION_READINESS.md`.
- Modified (`M `): `research/ANNOTATION_PROGRESS.md`; `research/ANNOTATION_WORKFLOW.md`; `research/BENCHMARK_PREPARATION.md`.

## Existing untracked paths

- `research/BNS_STEP2D_AMENDMENT_FOLLOWUP.md`
- `research/BNS_STEP2D_OFFICIAL_SOURCE_METADATA.md`
- `research/BNS_STEP2D_PENALTY_EXTRACTION_ANALYSIS.md`
- `research/BNS_STEP2D_PENALTY_FIELD_DIFFERENCE_AUDIT.csv`
- `research/BNS_STEP2D_RETRIEVAL_IMPACT_ASSESSMENT.md`
- `research/BNS_STEP2D_SECTION_RECONCILIATION.csv`
- `research/BNS_STEP2F_AMENDMENT_STATUS_FINAL_REVIEW.md`
- `research/BNS_STEP2F_COMPLETE_SECTION_RECONCILIATION.csv`
- `research/BNS_STEP2F_FINAL_RECOMMENDATIONS.md`
- `research/BNS_STEP2F_OFFICIAL_PDF_VERIFICATION.md`
- `research/BNS_STEP2F_PENALTY_FIELD_FINAL_AUDIT.md`
- `research/BNS_STEP2F_PUNISHMENT_FIELD_PROVENANCE.csv`
- `research/BNS_STEP2F_RETRIEVAL_CORPUS_POLICY.md`
- `research/sources/`

Step 2G outputs are additional to this baseline. The current Git status is not used to infer authorship or completeness of earlier changes.
