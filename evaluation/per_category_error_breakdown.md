# Per-category benchmark error breakdown

Source artifact: `C:\Users\rajse\Desktop\LawAid\evaluation\ablations\hybrid_rrf_offline\predictions.json`.
Evaluation mode: `offline_deterministic_baseline`.
Cases: 30. This is a deterministic offline baseline artifact.
Failure attribution uses stored retrieval ranks and returned `raw_analysis` sections. The exact prompt context text was not persisted, so the report does not claim a context-window omission unless the expected section is absent from the retrieval ranks.

## Failure counts

| Failure mode | Supported-section misses |
|---|---:|
| retrieval_miss | 19 |

## Requested categories

| Category | Case | Retrieval | Retrieved expected sections | Analysis output sections | Precision | Recall | Failure attribution |
|---|---|---|---|---|---:|---:|---|
| Robbery | T05 | lexical_fallback_only | none | 10;200;23;308;316;338;343;354;66;72;8 | N/A (no predicted supported sections) | 0.0000 | retrieval_miss:309 |
| Wrongful restraint | T14 | lexical_fallback_only | none | 101;121;132;183;2;255;256;3;303;335;356;53 | N/A (no predicted supported sections) | 0.0000 | retrieval_miss:126 |
| Cheating | T16 | lexical_fallback_only | none | 153;183;189;2;316;324;335 | N/A (no predicted supported sections) | 0.0000 | retrieval_miss:318 |

Precision is N/A when a case has no predicted supported section; a zero precision value is not substituted.
The source pilot has one case per category. These rows are diagnostic observations, not category-generalization estimates.
