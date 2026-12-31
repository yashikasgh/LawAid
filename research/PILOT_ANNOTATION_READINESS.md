# Pilot annotation readiness

Updated: 2026-12-30, after Step 3E privacy/narrative corrections.

## Prepared cases and source verification

The supplied source-verification addendum records official judgment PDFs opened and visually checked for 11 source records. The current blinded pilot contains eight cases, `PILOT-001`–`004`, `006`, `008`, `010`, and `011`. The three deferred records remain restricted: `PILOT-005` (complex case reserved for later), `PILOT-007` (needs fuller theft complaint/FIR), and `PILOT-009` (needs original complaint/FIR). The four other held/special cases remain separate. **No original FIR was separately obtained** for any record.

## Corrections now applied

- `PILOT-002`: restored the source-reported ₹11 lakh amount because it may be material to understanding the alleged transaction. This is subject to pre-distribution privacy review; no unrelated financial identifiers were added.
- `PILOT-003`: the packet now contains only the initial incident account and abdominal injury. CCTV and hospital/judicial context are held in restricted source-context fields; the packet does not state what the complainant knew about CCTV.
- `PILOT-004`: the packet retains the incident sequence, relationships, hammer assault, later shop assault and threats. Subsequent medical evidence and cross-FIR information are separate restricted context fields.
- `PILOT-006`: the packet contains only the discovery-time tampered shutter and missing ₹10 lakh. Fingerprints, seized iron rod, crime-team activity, later CCTV and recoveries are in a restricted post-report timeline.
- `PILOT-008`: the packet contains the online complaint about the allegedly unauthorized ₹95 lakh transfer by unknown persons. The compromised-phone and impersonation mechanism and related investigative details are restricted from annotators.

All eight narratives and relevant-fact arrays are identical between the two packets. Gold-label fields remain blank. No source-section list, case caption, court, FIR number, URL, retrieval prediction, or post-report investigation detail appears in the reviewer packets. Changes and rationale are recorded in `PILOT_CORRECTION_LOG.md`.

## Human review still required

Two independent human annotations are pending. Reviewers must annotate separately, remain blinded to the AI preliminary file and one another’s responses, and explain every proposed provision. A qualified human adjudicator must confirm agreement or resolve disagreement while preserving both originals. No gold labels, adjudication, or train/test splits have been created.

Privacy review is still required before reviewer sharing. The exact ₹11 lakh, ₹10 lakh, and ₹95 lakh amounts and unusual incidents may permit source re-identification. `PILOT-004` includes sensitive family facts and a cross-FIR in the restricted context; `PILOT-010` includes serious injury and death; `PILOT-011` includes a father/son relationship in a rural setting. Do not remove legally relevant details automatically; obtain a privacy/legal custodian’s decision.

## AI preliminary file security

The separate AI preliminary annotation remains preserved as a research artifact and is not an annotation input. It was removed from the Git index without deleting the local file; the exact file and containing directory are ignored by Git. Local Git history has no commit for this path. A read-only GitHub path-history query returned no matching commits, and the file was absent on all six advertised branches. No prior push to the configured remote was found. This cannot establish absence from deleted refs, forks, caches, or other copies. The ACL’s inherited SID `S-1-5-21-710308276-4237425640-418761961-2593396871` did not map to a local user or profile; the local account list belongs to a different SID domain. That exact unresolved entry was removed after identification. Final ACLs on the AI review directory/file grant access only to the current account, SYSTEM, and Administrators.

## Import after adjudication

After both files are submitted and locked, compare them with `evaluation.annotation_comparison`. The tool reports differences and preserves both submissions; it does not create labels. Only a human adjudicator may finalize sections. The custodian may then import adjudicated section/title pairs into `candidate_cases.jsonl`, set `annotation_status` and `adjudication_status` to `adjudicated`, and set `label_origin` to `human_adjudication`. Keep all splits unassigned until a later approved split procedure.

## Step 3H v2 privacy transformation status

Updated 2026-12-30 UTC. The v1 packets remain byte-for-byte unchanged and are preserved with verified protected backups. New v2 reviewer packets are `evaluation/datasets/pilot_annotation/annotator_1_v2.jsonl` and `annotator_2_v2.jsonl`. The two v2 files contain identical eight-case content and blank annotation fields.

PILOT-001, 002, 003, 004, 006, 008, and 010 received only the specified wording generalisations. PILOT-011 is unchanged pending qualified review of proposed relationship/livestock substitutions. The exact ₹11 lakh, ₹10 lakh, and ₹95 lakh amounts remain unchanged. PILOT-004 retains “brother”; PILOT-010 retains head injury and death. Later investigation context remains excluded from reviewer narratives.

Provisional handling: PILOT-001 and PILOT-003 are conditional candidates for controlled external annotation after privacy-custodian approval; PILOT-002, PILOT-004, PILOT-006, and PILOT-008 are restricted-access candidates pending legal/privacy review; PILOT-010 and PILOT-011 remain restricted sensitive cases with no external-sharing approval. Overall dataset status remains **HOLD**; no case is approved for immediate reviewer sharing and the packets are not declared anonymous.

The Step 3H transformation log is `research/PILOT_STEP3H_TRANSFORMATION_LOG.md`; the current v2 fidelity report is `research/PILOT_NARRATIVE_FIDELITY_AUDIT_STEP3H.md`. The older narrative-fidelity report remains a historical pre-Step-3E record. Evaluation tests: 71 passed; privacy/security tests: 18 passed; retrieval tests: 60 passed plus 8 subtests; compileall passed; candidate validator returned valid, 8 records, 0 errors. No production retrieval or ChromaDB collection was changed.

## Step 3I protocol preparation

Prepared `PILOT_LEGAL_ANNOTATION_CODEBOOK.md`, `PILOT_INDEPENDENT_ANNOTATION_PROTOCOL.md`, `PILOT_ANNOTATION_SCHEMA.json`, `PILOT_ANNOTATION_TEMPLATE_EXAMPLE.json` (synthetic blank only), `PILOT_REVIEWER_INSTRUCTIONS.md`, `PILOT_REVIEWER_APPROVAL_CHECKLIST.md`, `PILOT_INTER_ANNOTATOR_AGREEMENT_PLAN.md`, and `PILOT_STEP3I_DEPENDENCY_REGISTER.md`. The schema test uses synthetic placeholder data and does not create an annotation. No real approval is recorded; checklist gates remain PENDING.

Both v2 packets passed current verification with identical hashes `d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a`; all annotation fields remain blank. The candidate validator remains valid with 8 records and 0 errors. The project corpus has a local hash and 358 section rows, but source provenance documentation still does not establish a pinned authoritative edition or complete official-text verification. Therefore no approved statutory reference is yet available for annotation. Status remains **HOLD — No reviewer sharing or annotation has been authorised.**

Step 3I validation: the packet verification passed (8 matching IDs, identical narratives/facts, blank annotation fields, required details preserved, and PILOT-011 unchanged). Both current v2 SHA-256 values match: `d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a`. Schema/template tests: 4 passed; all evaluation tests: 75 passed; security tests: 18 passed; retrieval tests: 60 passed plus 8 subtests; compileall passed; candidate validator: valid, 8 records, 0 errors. No reviewer sharing or annotation is authorized.

## Step 2B statutory verification and provenance status (2026-12-30 UTC)

A read-only Step 2B audit identified the official BNS Act record and original Gazette assent/commencement sources, and rechecked the local 358-section structured corpus plus the isolated 536-record research collection. The local structured files are internally consistent, and the research collection metadata records the expected Nomic model/digest and 768 dimension. However, the local raw PDF could not be authenticated against a retrieved official PDF, the 358 section texts were not independently reconciled against pinned official bytes, `bns_sections_enriched.json` has no identified writer, and parser replay was blocked by missing PyMuPDF. Later amendment proposals through the cutoff also have unresolved final status. **Statutory reference approval remains NOT VERIFIED; overall pilot HOLD remains unchanged.** See `BNS_OFFICIAL_SOURCE_VERIFICATION_AUDIT.md`, `BNS_CORPUS_PROVENANCE_MANIFEST.json`, `BNS_SECTION_RECONCILIATION.csv`, `BNS_CORPUS_REPRODUCIBILITY.md`, `BNS_AMENDMENT_STATUS_REGISTER.md`, and `BNS_STEP2B_ISSUE_REGISTER.md`. No Step 3 history, packets, labels, or split assignments were changed by this addendum.


## Step 2C official source and amendment lifecycle status (2026-12-30 UTC)

Official Gazette and India Code PDF byte acquisition remained blocked by DNS resolution failure; no official PDF bytes or hashes were obtained. Accordingly, section-level reconciliation remains stopped and the statutory baseline remains **NOT APPROVED / NOT VERIFIED**. A safe parser replay in the project virtualenv reproduced all 358 section IDs, numbers, titles, chapters, and text values; 302 heuristic penalty fields differed, and no corpus files were altered. The research collection was inspected via read-only SQLite only. Amendment lifecycle findings are recorded conservatively; proposed bills are not treated as operative law. No pilot labels or splits were changed. See the six `BNS_STEPC_*` reports and CSV.


## Step 2D official source and penalty-field audit status (2026-12-30 UTC)

Both requested official PDFs are missing from `research/sources/official/`; no official section comparison was performed (0/358, all unresolved). A fresh in-memory local parser replay found 302 differences in the derived `penalty` field: all 302 stored values are blank while parser outputs are non-empty; the heuristic is overbroad and its output is not validated as legal data. Historical parser code contains the same heuristic, but enriched-file generation provenance remains unknown. The separate `penalty` key is not consumed by document construction/index input; the distinct enriched `punishment` field is included in retrieval document text and needs a controlled provenance decision. Research ChromaDB integrity was rechecked read-only (536 records, 358 sections, 768 dimensions, recorded Nomic model/digest). Amendment questions remain unresolved; no proposals were treated as operative. No corpus, annotations, collections, or experiments were changed/run.


Step 2D penalty-history clarification: Git parent `5756ff0^` contains 302 non-empty and 56 empty `penalty` values, and the fresh parser output matches that parent exactly across all 358 sections. Commit `5756ff0` replaced those 302 values with blanks and added the enriched corpus; the commit does not reveal the clearing rationale or script. This supports a data-transformation cause, not a parser-code change. The full historical/current/fresh values are now in the Step 2D penalty CSV.


## Step 2F official source and retrieval corpus audit (2026-12-30 UTC)

Both requested PDFs are present/readable with hashes and metadata recorded in `BNS_STEP2F_OFFICIAL_PDF_VERIFICATION.md`. Row-level India Code reconciliation: 356 `FORMATTING_ONLY_DIFFERENCE`, one `EXTRA_LOCAL_TEXT` (section 358; statutory body matches, local field appends the following Statement of Objects and Reasons), and one `UNRESOLVED` (section 146); titles and chapter assignments are reported matching for all 358. The original Gazette’s 358 section results remain unresolved pending full visual review. This does not establish current law through 30 Dec 2026.

The 302 parser penalty values remain un-restored; the parser’s heuristic issues and history are recorded. The retrieval-visible punishment field matches local BNSS Schedule I extraction for 287 sections and is blank for 71; legal accuracy remains unresolved because Schedule I itself describes its table as indicative of substance only. Recommended primary E1–E4 policy: statutory text only, with Schedule I metadata excluded from primary retrieval input. No corpus/index/annotation change and no E1–E4 run occurred. Overall statutory verification remains **NOT VERIFIED**.

## Step 2G corpus closeout update (2026-12-30 UTC)

Section 146 was resolved by targeted visual comparison: the prior mismatch was the following Chapter VII heading at the local extraction boundary. Section 358 was resolved at the boundary: subsections (1)–(4) are section text; the following Statement of Objects and Reasons is separate. The original Gazette extraction identified all 358 section anchors; body comparison classified 299 exact-after-normalization, 39 punctuation differences, and 19 unresolved. The 19 unresolved sections are excluded from a separate 339-record statutory-only research candidate. Candidate SHA-256 and generation details are in `BNS_STEP2G_CORPUS_CANDIDATE_MANIFEST.json`. The candidate is not legally approved and is not the complete law in force on 30 Dec 2026. E1–E4 still use the enriched existing research collection and were not run.

Annotation dependencies remain open: no qualified legal annotators or separate adjudicator confirmed; privacy-custodian and institutional approval pending; reviewer access/confidentiality controls pending; original FIRs not separately obtained; exact-amount and case-specific legal questions require qualified review. External annotation remains **HOLD**. No reviewer packets, labels, splits, production data, or ChromaDB were changed.

## Step 3 final preparation update (2026-12-30)

The active v1 packet paths remain at their v1 hash and were not overwritten. The preserved v2 files `annotator_1_v2.jsonl` and `annotator_2_v2.jsonl` each match the requested SHA-256 `d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a`; their eight neutral IDs, narratives, and facts match, and annotation fields remain blank. The Step 3H transformation log records required amount and sensitive-fact preservation. No reviewer identity, annotation, adjudication, or split exists.

Prepared the final privacy register, reviewer-role register, privacy review/sign-off materials, legal review guide and 358-row sign-off template, statutory dependency register, adjudication protocol, fail-closed submission validator and synthetic tests, and `evaluation/data/lawaid_benchmark_v1/` scaffolding. Its eight `cases.jsonl` rows are copied from v2 neutral packet content; both independent annotation files and adjudicated-label file are empty. The manifest states the exact packet hash, judgment-derived source limitation, unapproved statutory candidate, pending approvals, and `NOT_CREATED` split.

**Sharing remains HOLD.** Case-wise privacy approval, institutional authorization, secure reviewer access, qualified annotator/adjudicator confirmation, and statutory corpus approval remain outstanding. Original FIRs were not separately obtained. No independent annotations or gold labels exist. Step 2G remains **C — NOT READY FOR CORPUS FREEZE**: 339 provisional records, 19 unresolved exclusions, and zero legal approvals. No E1–E4 experiments, embeddings, retrieval collections, or legal corpus records were changed.
