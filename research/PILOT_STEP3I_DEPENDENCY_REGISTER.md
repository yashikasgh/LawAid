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
| D7 | Step 2 official BNS source verification and corpus provenance remain incomplete. | PENDING | Pin exact official edition/version, retrieval date, checksum, amendment status; complete section/text comparison and document transformations. | No approved statutory reference for annotation. |
| D8 | Exact-amount relevance and other case-specific legal questions remain subject to qualified review. | PENDING | Written provision-aware review of amounts and relationships/sequences without relying on source-reported sections as gold. | Classification/generalisation decisions remain open; relevant cases stay restricted. |
| D9 | No gold-standard annotations or adjudicated labels currently exist. | PENDING | Two independent annotations followed by documented human adjudication of disagreements. | No gold dataset, test labels, or benchmark metrics. |

## Current source and packet facts

The local validation corpus `ai/rag/data/processed/bns_sections_enriched.json` has 358 unique section-number rows and recorded SHA-256 `7ed4733180adca2b8e374a25f2321212e4cfb4df6b7024e33d20f2a167f09137`. Existing `BNS_SOURCE_PROVENANCE.md` and `BNS_CORPUS_AUDIT.md` explicitly limit what this establishes: the local consistency work is not an independent full comparison against a pinned official statutory edition, and corpus derivation/retrieval history remains incomplete. The hash identifies a local file, not legal authority or edition authenticity.

The eight v2 packet hashes are recorded in the Step 3H log and are identical between reviewers. V2 labels are blank; the candidate validator reports eight structurally valid unadjudicated records. These facts do not resolve D1–D9.

## Release condition

The overall status remains **HOLD — No reviewer sharing or annotation has been authorised.** The responsible legal/privacy/institutional authorities must document all applicable approvals. No dependency is treated as complete by this preparation package.
