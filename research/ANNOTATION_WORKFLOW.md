# Blinded dual-annotation and adjudication workflow

## Roles and qualifications

Use two independent annotators with demonstrated familiarity with Indian criminal law and the BNS text. At least one adjudicator must have legal expertise sufficient to interpret statutory elements and exceptions. Data curators may check source records, privacy, JSON shape, and split integrity; they must not supply legal labels unless assigned and qualified as an annotator.

## Intake and case preparation

1. Register a source in `evaluation/datasets/source_manifest.json` with stable `source_id`, source title/type, URL or local reference, publication/court information where applicable, permission/research-use review, and original source-case ID.
2. A curator creates a complaint narrative only from traceable material, records transformations and de-identification, and preserves legally relevant facts without adding new facts. Historical IPC material must be separately flagged for BNS-transition review; never infer BNS provisions from an IPC number alone.
3. Assign `case_id` and `case_family_id`; deduplicate and review near-duplicates before assigning a split. Reserve whole source-case/family groups for one partition.
4. Keep all E1–E4 outputs, retrieved provisions, and model scores hidden from both annotators until their independent submissions are locked.

## Independent annotation

Each reviewer receives the narrative, source/provenance packet, and the frozen BNS corpus edition only. The reviewer records proposed section numbers, exact corpus titles, relevant facts per provision, a short rationale, ambiguity/missing facts, and confidence/uncertainty notes. Set `blinded_to_models` to true only if that condition was met. Use pseudonymous reviewer IDs. The two submissions must be stored separately in `annotator_reviews`; neither reviewer may inspect the other submission before submitting.

## Adjudication

After both submissions are locked, compare section sets, facts, rationales, and uncertainty notes. If the reviewers disagree, an independent legal adjudicator examines the complaint and statutory text, records the decision and reason for every changed or rejected provision, and preserves both original submissions. Never resolve a disagreement by majority vote alone or by model output. If the available facts do not support a reliable decision, retain the case as uncertain/insufficient-information and exclude it from section-retrieval scoring unless an evaluation protocol defines that outcome.

If reviewers agree, the adjudicator may record confirmation and rationale. Only the adjudicator writes final `gold_bns_sections` and sets `label_origin` to `human_adjudication`. No model-origin value is accepted as gold.

## Split freeze and access control

Use source-case/family-level assignment with the fixed seed `20261230`. With enough eligible reviewed groups, deterministically shuffle groups using that seed, assign the planned 45 development cases and 155 locked-test cases, then review category coverage and all similarity/fact-overlap alerts. Never split siblings across partitions. Record the manifest checksum and split assignment date. Keep locked-test narrative/label files outside paths consumed by routine E1–E4 tuning; access should be limited to the benchmark custodian and adjudicator until the protocol is frozen. The current `locked_test.jsonl` is empty, so no test labels are available to the runner.

## Current workflow state

The intake now has 11 provisional cases prepared as neutral packets and 4 held/special-review cases kept separate. No annotator submissions or adjudications exist. The supplied source metadata has not been independently re-fetched in this preparation. See `PILOT_ANNOTATION_READINESS.md`, `ANNOTATION_PROGRESS.md`, and `DATASET_QUALITY_REPORT.md` for current counts and caveats.
