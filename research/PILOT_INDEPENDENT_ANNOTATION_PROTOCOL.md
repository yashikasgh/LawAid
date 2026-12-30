# Independent legal annotation protocol — LawAid pilot

## Status

Protocol prepared for later qualified human review. It does not authorize annotation or packet distribution. The dataset remains **HOLD** pending legal, statutory-source, privacy, and access approvals. No annotation is present in the candidate dataset.

## 1. Purpose and unit

For each supplied complaint-time narrative, identify BNS 2023 provisions that are supported, conditional, not supported, or insufficiently established by the narrative. The task is not to decide guilt, reproduce police/court charges, predict a court result, or advise an original complainant. Narratives are judgment-derived complaint-time summaries; original FIRs were not separately obtained, so they are not independently verified verbatim FIRs.

The unit is one neutral case ID and the full alleged event sequence in that packet. Reviewers must not infer facts from case identity, police history, court outcomes, the source mapping, AI preliminary work, or outside knowledge of an underlying case.

## 2. Preconditions — all must be met before access

1. A qualified legal reviewer and separate qualified adjudicator are identified and their qualifications recorded.
2. A qualified legal custodian approves this codebook and resolves the legal questions marked pending.
3. The intended official BNS edition is independently verified, pinned by citation/version and SHA-256, and approved for reviewer use. The local enriched JSON is not sufficient proof of statutory authority/currentness.
4. The privacy custodian makes and records case-wise residual-risk decisions. PILOT-002/004/006/008 remain restricted pending legal/privacy review; PILOT-010/011 remain sensitive and restricted, with no external-sharing approval.
5. Institutional ethics/data-governance applicability, confidentiality, no-redistribution, access, retention, and secure deletion decisions are recorded.
6. A coordinator verifies both v2 files and provides only the approved reviewer packet and statutory reference. No mapping, candidate dataset, source manifest, intake/verification addendum, held/deferred file, source-record context, or AI preliminary artifact is provided.
7. Record the exact packet SHA-256 delivered to each reviewer. If a reviewer’s hash does not match the approved v2 hash, stop and contact the coordinator without annotating.

Until all gates pass, keep **HOLD** and do not send packet contents to reviewers.

## 3. Independent annotation workflow

1. The coordinator assigns two distinct anonymous reviewer codes. Each reviewer receives the same eight neutral IDs, identical v2 narratives/facts, same packet version/hash, same codebook, and same pinned statutory reference.
2. Reviewers work separately in access-controlled storage. They cannot see the other reviewer’s submission, AI preliminary annotations, source-reported sections, case identities, restricted source mapping, or any prior predicted provisions.
3. Reviewers must not search names, unique phrases, amounts, facts, judgments, news, or public databases to identify a source case. If a reviewer recognizes a case or receives outside information, they stop, notify the custodian, and record a conflict/contamination incident without describing source identities in the shared annotation file.
4. For each considered provision, record the statutory section/subsection and exact title from the approved text, one of the four classifications, exact narrative evidence/locator, ingredient reasoning, missing elements, contrary/limiting facts, confidence, and condition where required.
5. Record all plausible alternatives considered; do not force a provision when facts are missing. A blank or “not determinable” response is permitted and should be explained.
6. Complete the overall insufficiency flag, additional facts needed, and comments. Use only the supplied narrative; do not add assumptions about intent, ownership, relationship, injury severity, value, or chronology.
7. Save one independent submission per reviewer in their own restricted location. Do not exchange drafts or discuss case-specific conclusions before both submissions are locked and timestamped.
8. The coordinator records receipt time and hash of each submission and preserves each original as read-only. No original response is overwritten during comparison or adjudication.

## 4. Classification and special cases

Follow `PILOT_LEGAL_ANNOTATION_CODEBOOK.md`. In brief: SUPPORTED is narrative support for material elements under the approved text, assuming allegations only for coding; CONDITIONAL names a specific unresolved condition; NOT_SUPPORTED means the narrative does not support the element; INSUFFICIENT_INFORMATION means the narrative cannot resolve the provision without guessing. None is a guilt finding.

For multi-offence sequences, annotate distinct candidate provisions separately. For possible overlap, explain the issue instead of choosing silently. Do not infer a more serious offence from an outcome alone. Record non-criminal/unclear cases without forced positive sections. Additional facts should be specific and limited to what would resolve the legal element question.

## 5. Independent submission schema and locking

Each reviewer produces an `independent_annotation` record conforming to `PILOT_ANNOTATION_SCHEMA.json`. `record_type` must remain `independent_annotation`; adjudication fields are not allowed in this record. A submission requires packet version/hash, reviewer code, statutory reference version/hash, proposed provisions, overall insufficiency, comments, and submission timestamp. A draft may remain incomplete; a submitted annotation cannot claim an approved statutory reference unless the approval evidence is recorded.

Before comparison, preserve original files, calculate SHA-256, mark them read-only, and record timestamp and reviewer code separately from case/source identity. If either reviewer requests withdrawal/correction before lock, preserve the prior version and record a new version rather than overwrite.

## 6. Adjudication after both submissions are locked

Only after independent submissions are complete may the coordinator compare them. Compare (a) section sets, (b) classification per common/candidate section, (c) missing-element analysis, (d) overall insufficiency, and (e) confidence/reasoning differences. Categorize disagreements (provision selection, statutory element, factual interpretation, missing information, overlap/severity, or confidence).

Refer unresolved legal disagreements to a separately qualified adjudicator. The adjudicator receives both preserved submissions, the same approved packet and pinned statute, and no AI/source-section suggestions. They record a distinct adjudication record with both original submission hashes, final decision, reasons, unresolved issues, adjudicator code, and timestamp. Never edit either annotator’s original. The candidate dataset can be updated only later through an approved import procedure after adjudication; it is not updated in this preparation step.

## 7. Confidentiality and incident handling

Approved reviewers may use the packet solely for this study. They must not redistribute, publish, copy to public/cloud repositories, discuss with the other reviewer before lock, or attempt to identify underlying cases. Use only institution-approved encrypted storage and transfer. Report misdelivery, accidental source recognition, unauthorized access, or loss to the custodian promptly. The coordinator maintains access/retention/deletion records.

## 8. Stopping rules

Stop annotation and notify the coordinator if packet hash/content differs, statutory reference is not the approved pinned copy, source identity or section history becomes visible, external information contaminates a case, or a material fact cannot be interpreted without assumptions. Do not repair the packet, substitute source facts, or consult outside sources independently.
