# Step 3I dependency register

Preparation status: **HOLD**. This register records unresolved prerequisites only; it does not infer approvals or start annotation.

| ID | Dependency | Current status | Evidence needed to resolve | Blocking effect |
|---|---|---|---|---|
| D1 | Qualified legal reviewers have not been confirmed. | PENDING | Restricted verification of both annotators’ relevant legal qualifications/experience. | No annotation access or start. |
| D2 | Independent legal annotations have not been completed. | PENDING | Two separately locked submissions under the approved protocol. | No agreement computation or candidate gold labels. |
| D3 | Separate qualified adjudicator has not been confirmed. | PENDING | Qualification verification and conflict/separation record. | Disagreements cannot be adjudicated. |
| D4 | Privacy-custodian approval remains pending. | PENDING | Case-wise residual-risk decisions, including exact amounts and sensitive cases. | No reviewer sharing; HOLD remains. |
| D5 | Controlled reviewer-access arrangements remain pending. | PENDING | Approved named-user access, independent storage, secure transfer, no-redistribution terms, logging, retention, and deletion controls. | No packet distribution. |
| D6 | Original FIR documents were not separately obtained. | UNRESOLVED | Lawful acquisition and provenance if needed; otherwise retain explicit judgment-summary limitation. | Narratives cannot be called verbatim FIRs; complaint-time fidelity has a boundary. |
| D7 | Official BNS source comparisons remain partly unresolved; legal corpus approval is pending. | PENDING — Step 2G produced a separate 339-record candidate, excluded 19 unresolved source comparisons, and did not establish the current 2026 legal baseline. | Qualified legal review of unresolved sections, acceptance of the dated source edition and transformations, and completion of relevant amendment/commencement status. | No approved statutory reference for annotation; external annotation remains HOLD. |
| D8 | Exact-amount relevance and other case-specific legal questions remain subject to qualified review. | PENDING | Written provision-aware review of amounts and relationships/sequences without relying on source-reported sections as gold. | Classification/generalisation decisions remain open; relevant cases stay restricted. |
| D9 | No gold-standard annotations or adjudicated labels currently exist. | PENDING | Two independent annotations followed by documented human adjudication of disagreements. | No gold dataset, test labels, or benchmark metrics. |

## Current source and packet facts

The local validation corpus `ai/rag/data/processed/bns_sections_enriched.json` has 358 unique section-number rows and recorded SHA-256 `7ed4733180adca2b8e374a25f2321212e4cfb4df6b7024e33d20f2a167f09137`. Existing `BNS_SOURCE_PROVENANCE.md` and `BNS_CORPUS_AUDIT.md` explicitly limit what this establishes: the local consistency work is not an independent full comparison against a pinned official statutory edition, and corpus derivation/retrieval history remains incomplete. The hash identifies a local file, not legal authority or edition authenticity.

The eight v2 packet hashes are recorded in the Step 3H log and are identical between reviewers. V2 labels are blank; the candidate validator reports eight structurally valid unadjudicated records. These facts do not resolve D1–D9.

## Release condition

The overall status remains **HOLD — No reviewer sharing or annotation has been authorised.** The responsible legal/privacy/institutional authorities must document all applicable approvals. No dependency is treated as complete by this preparation package.


## Step 2G corpus closeout note

Step 2G resolves the targeted section 146 extraction boundary and the section 358 post-section Statement of Objects and Reasons boundary. It leaves 19 Gazette body comparisons unresolved and excluded from the candidate. The candidate has no qualified legal-review approvals. All non-corpus dependencies D1–D6 and D8–D9 remain pending or unresolved as listed above; automated source checking does not satisfy them. External annotation remains **HOLD**.

## Step 3 final preparation update (2026-12-30)

Prepared privacy/legal sign-off materials and an empty benchmark scaffold; these documents do not satisfy human dependencies. The v2 packet files (not the v1 files at the unsuffixed paths) match the frozen expected SHA-256. No labels, adjudication, reviewer identities, approvals, or splits were created. The annotation intake utility requires an explicitly approved statutory registry before it will accept submitted annotations. Case sharing remains HOLD. See `PILOT_FINAL_PRIVACY_REVIEW_GUIDE.md`, `PILOT_FINAL_REVIEWER_REGISTER.csv`, `PILOT_FINAL_ADJUDICATION_PROTOCOL.md`, and `PILOT_FINAL_BENCHMARK_DATASET_MANIFEST.json`.
