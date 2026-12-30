# Step 3F — Final privacy and re-identification audit

Audit date: 2026-12-30. This is a read-only assessment of the current eight-case pilot packets. The existing packets, candidate dataset, reports, and restricted mapping were not changed. No source identity, case caption, court, URL, FIR detail, or restricted source section is reproduced here. Restricted mapping details were compared locally only.

## Scope and method

Read the current readiness, privacy, and narrative-fidelity reports; both reviewer JSONL packets; the candidate JSONL and schema validator; the restricted source mapping; and the source manifest. Parsed both packets and compared every record. The existing candidate validator was run against `evaluation/datasets/candidate_cases.jsonl`; it returned `valid`, 8 records, and 0 errors. A read-only packet comparison found 8 records in each file, identical IDs and content, blank annotation fields, and no source-like keys in the reviewer packets.

The risk ratings below are qualitative assessments of whether a person familiar with public court records could recognize a case from the combination of facts. No external reverse search or public-record identity lookup was performed. The ratings are not a guarantee against identification.

## Case-wise assessment

| Case | Direct identifier findings | Re-identification risk and reason | Potentially identifying facts; legal materiality | Minimum proposed transformation | Reviewer-sharing decision |
|---|---|---|---|---|---|
| PILOT-001 | No name/initial, case or FIR number, court, contact detail, address, organization name, URL, or exact location observed. Roles are generic. | **Medium.** The combination of a commute, four participants, restraint, a left-ear strike, and separate taking of a phone and bag may match a public narrative. | Participant count, restraint, force, injury, and separate property-taking sequence are potentially material. The “returning home from work” detail is not necessary to preserve the alleged sequence. | Generalize the commute to “was travelling” or remove it. Keep the number/roles, force, injury, and separate taking facts pending legal review. | **Conditional** — privacy custodian review before sharing. |
| PILOT-002 | No direct identifier observed. No bank, contact, account, vehicle, organization, or source identifiers in the packet. | **High.** An exact ₹11 lakh amount combined with a cross-border gold offer, an intermediary, an accompanying relative, and a motorcycle snatching sequence is distinctive. | The amount may affect value-sensitive classification and is material to the alleged exchange; its exact value may also enable matching. Cross-border offer and handover/snatching sequence are material context. The accompanying person’s exact family relationship may be generalizable. | Keep the amount pending a legal review of any applicable value threshold. If exact value is not required, use a legally reviewed value band or “a substantial amount.” Consider “gold offered from another country” and “an accompanying person” while retaining the alleged offer, handover, snatching, and participants’ actions. | **Hold** — decide amount granularity with legal/privacy reviewers before sharing. |
| PILOT-003 | No direct identifier observed; “neighbours” is a relationship descriptor, not a name or address. | **Medium.** A firearm discharge during an intervention, with abdominal injury, is uncommon and may be searchable in combination. No date or exact location appears. | The intervention, alleged firing, and injury are central. Body region can be relevant to injury characterization; do not remove without legal review. “Neighbours” is not obviously needed to preserve the incident. | Consider “two people arguing” instead of “two neighbours arguing.” Retain the firearm and injury facts unless a legal reviewer confirms a safe broader description. | **Conditional** — sensitive-fact review before sharing. |
| PILOT-004 | No direct identifier observed. “Brother,” “relatives,” “shared building,” and “nearby shop” are generic but jointly descriptive. No cross-FIR number or reference is in the packet. | **High.** A family property dispute across two locations involving attempted door/lock damage, a hammer assault, threats, and a later group assault is a distinctive multi-event pattern. | The sequence, alleged damage, threats, weapon, and separate later event are material. Family relationship and shared-building details may matter to context but may be generalized if legal reviewers confirm. | Consider “family members” for “brother” and “shared premises” for the floor-specific dispute; replace “nearby shop” with “another location.” Preserve the two-event order, alleged acts, hammer, and threats. | **Hold** — assess the distinctive family/location combination. |
| PILOT-006 | No direct identifier observed. Shop/employee are generic roles; no shop name or exact location appears. | **High.** The exact ₹10 lakh loss combined with a tampered shop shutter and morning discovery is a distinctive public-record search key. | Missing cash and possible entry/tampering are central. The exact amount may be legally material if a provision or threshold turns on value. Employee/shop-owner roles and discovery sequence help explain how the loss was found. | Keep the exact sum until a legal reviewer checks value thresholds. If exact value is unnecessary, replace it with an approved amount band. “Shop” may become “commercial premises”; preserve tampering and discovery order. | **Hold** — amount and source distinctiveness need review. |
| PILOT-008 | No direct identifier observed. No company, bank, account, IFSC, phone, URL, or named employee appears. “Company director” and “company bank account” are generic but reveal an organizational setting. | **High.** ₹95 lakh, an allegedly unauthorized organizational transfer, and an online complaint form a highly distinctive combination. | Unauthorized transfer and complaint are central. Exact amount may affect value-sensitive classification and is material, but also strongly identifying. The director/company wording may be generalized without losing the transfer allegation. | Keep the amount pending legal threshold review; if not essential, use a legally reviewed range. Consider “an organization’s account” and “an authorized representative” while preserving the alleged unauthorized transfer and online complaint. | **Hold** — resolve amount granularity and organization-role wording before sharing. |
| PILOT-010 | No direct identifier observed. “Friend,” “mutual acquaintance,” and “upper floor” are generic; no date or exact location appears. | **High.** A stone blow followed by a motorcycle departure, interception, group assault with sticks/bricks, head injury, and later death is a rare and sensitive sequence. | The initial blow, later assault, participant count, means used, head injury, and death are material to the incident and possible legal analysis. “Upper floor,” exact travel detail, and the reporting-to-police sentence are less likely to be necessary. | Consider “a person at the location” for “a person from an upper floor” and “later intercepted” for the short-distance detail. Consider removing the final reporting sentence if not needed. Preserve the separate initial and later assault sequence, weapons, injury, and death. | **Hold** — sensitive-case and re-identification review required. |
| PILOT-011 | No direct identifier observed. “Son,” livestock, and grazing activity are generic descriptors, but may be distinctive together. | **High.** A rural livestock-grazing dispute involving a parent and child, abuse, assault, threats, and injuries to both may identify a case to a local or record-familiar reader. | The confrontation, objection, assault/threats, and injuries are material. Exact kinship and animal type may be generalizable, subject to review for any legal relevance. | Consider “family member” for “son” and “livestock” for “buffaloes”; retain the grazing context only if useful. Preserve who objected, that both were allegedly attacked/threatened, and that both were injured. | **Hold** — sensitive relationship/context review required. |

“Material” here means potentially relevant to legal classification or understanding the alleged event, not a legal conclusion. A qualified legal reviewer must decide whether an exact amount, relationship, injury description, or sequence affects any applicable BNS provision. No provision or label is assigned by this audit.

## Direct identifier and blinding checks

- In both reviewer packets, the only record key is the neutral `PILOT-###` ID. No names or initials, case captions, court names, FIR/case identifiers, exact addresses, contact details, named organizations, URLs, or source citations were observed.
- Packet field sets contain no source metadata, source-reported sections, retrieval predictions, or AI prediction fields. Annotation fields are null/blank. The candidate dataset has empty `gold_bns_sections`, pending annotation state, and unassigned splits; no adjudication is represented.
- Both packets contain the same eight IDs and exactly matching narratives and fact arrays. Their fields expose no section-list field, legal section citation, or AI prediction field; narrative numbers are only neutral IDs and monetary values.
- The restricted source mapping contains re-linkage information and source details. Keep it, the source intake, verification addendum, and AI preliminary artifact inaccessible to reviewers.
- The internal candidate dataset is not a reviewer packet: it includes `source_id`, `case_family_id`, and `source_provenance` values that refer to restricted source records. Do not send that file to reviewers as-is. Create any reviewer export from the two blinded packet files, not from candidate records.
- The source manifest is an internal provenance/control document. It includes paths and aggregate counts, including a path to the restricted mapping. Do not include it in a reviewer bundle.

## Validator scope

`evaluation/benchmark_dataset.py` validates schema, IDs, duplicate/near-duplicate narratives, category/split values, canonical BNS section/title pairs, and annotation/adjudication rules. It does not detect PII, assess re-identification risk, compare against source identities, or establish anonymization. Its successful result is structural validation only.

## Dataset-level privacy assessment

No direct identifier was observed in the reviewer-facing packets, but the pilot is **pseudonymized, not demonstrated anonymous**: neutral IDs remain linkable to a restricted source mapping, and distinctive fact combinations may identify public cases without names. High-risk cases contain exact financial amounts or rare violent/sensitive sequences. The eight-case set is small, and a public-record reader may combine details across the narrative to locate a source. The risk assessment is deliberately conservative. No public-record reverse lookup was run, so actual matchability has not been measured.

The source provenance also has a scope limit: the manifest records judgment-level source verification for 11 records and no separately obtained original FIRs. Consequently, source summaries cannot establish exactly what was in the initial complaint in every case. Existing correction decisions appropriately separate known later investigation context for the affected records, but the original complaint text limitation remains.

## Unresolved privacy questions

1. Does each exact monetary amount need to remain exact for a legal threshold or a meaningful annotation decision? Obtain a provision-aware answer before any generalization.
2. Can the location/context terms (cross-border offer, shared building, shop, upper floor, grazing area) be safely generalized without removing legally material facts?
3. Are relationship terms such as relative, brother, son, and mutual acquaintance necessary for the legal question or only narrative context?
4. What secure delivery and reviewer-handling controls will prevent the mapping, candidate file, source manifest, and AI preliminary file from being bundled or cross-referenced?
5. Has a privacy/legal custodian reviewed the death and injury descriptions for reviewer sharing and retention?
6. Can the original complaint/FIR be obtained lawfully for any case where the judgment summary may conflate complaint-time allegations and later accounts?

## Proposed corrections (not applied)

- PILOT-001: generalize or remove the commute detail.
- PILOT-002: replace the exact amount only if legal review confirms an amount band preserves relevant thresholds; generalize country and accompanying-person details if they are not needed.
- PILOT-003: consider generalizing “neighbours” to “people”; retain alleged firing and injury pending legal review.
- PILOT-004: generalize shared-premises and second-location descriptors and, if legally safe, the precise family relationship; preserve the two-event sequence and alleged acts.
- PILOT-006: review the amount for threshold relevance; if safe, use an approved band and generalize “shop” to “commercial premises.”
- PILOT-008: review the exact amount; if safe, use an approved band and generalize company/director terminology.
- PILOT-010: generalize the upper-floor and short-distance details; consider removing the post-incident reporting sentence. Retain the fatal outcome and assault chronology.
- PILOT-011: consider “family member” and “livestock” in place of the precise kinship and animal type, subject to legal review.
- For any future reviewer bundle, export only the two blinded packet files and instructions; exclude the candidate dataset, source manifest, restricted mapping, source intake/addendum, deferred/held files, and AI preliminary annotations.

No proposed correction was applied. Any change must be separately reviewed for legal impact, staged, validated, and versioned without overwriting these files unless separately authorized.

## Existing report consistency note

The current Step 3D narrative-fidelity report contains observations describing pre-Step 3E packet text (including source-judgment wording and a cross-FIR mention in a reviewer narrative) that do not match the corrected packet files inspected for Step 3F. Treat those observations as historical/stale, not as descriptions of the current packets. The older privacy report likewise contains an earlier snapshot where the PILOT-002 amount was described as generalized. This Step 3F report reflects the inspected current packets; existing reports were not modified under the non-destructive instruction.

## Reviewer-sharing gate checklist

- [ ] Privacy/legal custodian signs off on each high-risk fact combination and any exact amount.
- [ ] Legal reviewer confirms proposed generalizations do not change provision-relevant facts or thresholds.
- [ ] Sensitive-case reviewer approves PILOT-010 and PILOT-011 for intended reviewers and handling.
- [ ] Reviewer export is generated only from the blinded packets; candidate dataset and source manifest are excluded.
- [ ] Restricted source mapping, intake/addendum, held/deferred records, and AI preliminary file are not included or accessible to annotators.
- [ ] Secure transfer, access control, retention, and deletion/return expectations are defined for reviewer copies.
- [ ] Both packets are checked again after any approved edits for identical facts, blank labels, no source leakage, and no newly introduced identifiers.
- [ ] Human reviewers are instructed not to search for or identify source cases and to report accidental recognition.
- [ ] Final sharing authorization and residual-risk acceptance are recorded by the responsible custodian.

**Gate status: HOLD.** No case is marked Ready at this stage. Cases rated Medium are Conditional once the listed review is complete; cases rated High remain on Hold pending documented privacy/legal decisions. This report does not declare the dataset anonymized.
