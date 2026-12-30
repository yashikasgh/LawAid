# Dataset collection report

## Status as of 2026-12-30

| Stage | Count |
|---|---:|
| Traceable source-backed complaint/judgment cases found in inspected repository | 0 |
| Cases converted into complaint narratives | 0 |
| Cases ready for human annotation | 0 |
| Independent annotations submitted | 0 |
| Cases requiring adjudication | 0 |
| Fully adjudicated cases | 0 |
| Development cases assigned | 0 / target 45 |
| Locked test cases assigned | 0 / target 155 |

The source search covered the repository’s evaluation, research, AI, template, and case-related files. `evaluation/ground_truth.json` has 30 pilot narratives and labels but no traceable source IDs/provenance or independent annotation records. It was not copied into the candidate bank or treated as gold. The repository’s FIR PDFs are blank forms, not case material. Details are recorded in `evaluation/datasets/source_manifest.json`.

## Current artifacts

`candidate_cases.jsonl`, `development.jsonl`, and `locked_test.jsonl` are empty. `annotation_template.jsonl` is a structural placeholder, not a case. No legal annotations, category counts, or benchmark results are asserted. Dataset targets remain 45 development and 155 locked test cases.

## Sourcing plan

1. Collect public judgments or authorized, de-identified complaint materials with stable URLs/citations, court/publication details, source-case IDs, and permitted research-use basis.
2. Have a legal researcher select candidate cases for BNS applicability. For pre-BNS judgments, flag the IPC-to-BNS transition and require independent mapping review.
3. Paraphrase only when source facts remain intact; record source spans and every transformation. Exclude materials whose provenance, rights, privacy, or fact integrity cannot be established.
4. Run source-level duplicate/near-duplicate screening, then blinded dual annotation and legal adjudication.
5. Freeze group-level splits only after enough eligible cases exist; do not fill quotas with fabricated narratives.

The benchmark is not complete and is not ready for accuracy evaluation.
