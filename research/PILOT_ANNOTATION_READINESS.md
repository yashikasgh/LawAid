# Pilot annotation readiness

## Prepared cases

The source intake contains 15 records: **11 provisional candidates** and **4 held/special-review cases**. The 11 provisional cases are mapped to neutral IDs `PILOT-001` through `PILOT-011`. Connected petitions under one FIR in the intake are represented by one candidate case; no separate petition rows were created. The 4 held/special records remain outside both annotator packets. There are **0 gold labels**, **0 reviewer submissions**, and **0 adjudicated cases**. No development/test split is assigned.

## Blinding and source handling

The two packet files contain identical case IDs, anonymized narratives, relevant facts, blank missing-information notes, and blank annotation fields. They exclude source URLs, case captions, court names, FIR numbers, recorded BNS sections, retrieval predictions, and other reviewer responses. The internal source mapping preserves the intake source URLs, source locators, court/proceeding details, source-derived facts, and BNS section mentions marked as source history only—not gold. It also records the 4 held cases and their screening reasons. The mapping and held-case file are excluded by `.gitignore`; NTFS permissions are restricted to the current user, SYSTEM, and Administrators.

## Reviewer fields requiring completion

Each reviewer independently fills missing-information notes; proposed BNS section identifiers and titles; facts supporting each proposed provision; legal reasoning for each provision; uncertainty notes; insufficient-information status; and alternative interpretations. Every provision requires a non-empty explanation. Reviewers must be legally qualified to interpret BNS elements and must not see source section lists or E1–E4 outputs before submission. A qualified legal adjudicator is required for disputes and final confirmation.

## Adjudication and benchmark import

After both submissions are locked, run:

```powershell
venv\Scripts\python.exe -m evaluation.annotation_comparison evaluation/datasets/pilot_annotation/annotator_1.jsonl evaluation/datasets/pilot_annotation/annotator_2.jsonl --output evaluation/datasets/pilot_annotation/comparison.jsonl
```

The comparison output preserves both original submissions, highlights differences, and does not create final labels. The human adjudicator records final sections and rationale in `adjudication_template.jsonl` (or a versioned copy), preserving both source submissions. Only after human confirmation should the custodian import the adjudicated section/title objects into `evaluation/datasets/candidate_cases.jsonl`, set annotation/adjudication statuses and `label_origin` to `human_adjudication`, and run the benchmark validator. Do not assign development/test splits during this pilot preparation.

## Remaining source and privacy limitations

These candidates are paraphrases of public court summaries, not independently verified original complaint files. Some judgments summarize different procedural stages or allegations; the source mapping records these details for authorized reviewers but they are intentionally withheld from initial annotators. The unusual case facts or monetary amounts may still be re-identifying. A privacy/legal custodian must review each narrative before external distribution. The mapping and held-case material are locally access-controlled, but distribution to annotators must use separate packet-only copies and a secure return channel.

This is a prepared pilot, **not a completed annotation dataset**. No legal ground truth or retrieval performance claim is made.
