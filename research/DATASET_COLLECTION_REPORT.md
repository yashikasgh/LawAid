# Dataset collection report

## Intake and preparation status — 2026-12-30

| Stage | Count |
|---|---:|
| Source-backed records supplied in intake | 15 |
| Provisional candidates packeted | 11 |
| Held/special-review cases kept separate | 4 |
| Candidate narratives prepared | 11 |
| Cases with any human annotation | 0 |
| Cases fully adjudicated | 0 |
| Development cases assigned | 0 / target 45 |
| Locked test cases assigned | 0 / target 155 |

The 11 provisional records are represented once per source case. Connected petitions arising from one FIR are not duplicated. The 4 held/special cases remain outside `candidate_cases.jsonl` and both annotator packets. Source URLs, locators, court/proceeding details, source-derived facts, and source-reported section references are preserved in the restricted `pilot_annotation/internal_source_mapping.json`. Source-reported sections are historical source data only and were not copied as gold labels.

The source records and URLs were accepted as provided in the intake; this task did not independently fetch or authenticate each judgment. See `PILOT_ANNOTATION_READINESS.md` for privacy and legal-review limits.

## Next collection steps

1. A custodian independently verifies source links, locators, and source-case/FIR grouping.
2. A privacy/legal reviewer approves each paraphrase for re-identification risk and fidelity to the cited facts.
3. Two qualified legal annotators submit independently while blinded to source mappings and system outputs.
4. A legal adjudicator confirms agreed labels or resolves disagreements while preserving both original submissions.
5. Keep all cases unassigned until split-generation and leakage review are approved.

The pilot is prepared for human review; it is not a completed gold-standard benchmark.
