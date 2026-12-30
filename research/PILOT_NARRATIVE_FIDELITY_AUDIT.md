# Pilot narrative fidelity audit

Audit timestamp: 2026-12-30 14:34 UTC. Comparison basis: the restricted source summaries, source locators, review notes, and corrected narrative fields in the supplied verification addendum as preserved in `pilot_annotation/internal_source_mapping.json`. The addendum reports official judgment PDFs opened and visually checked. Original FIRs were not separately obtained, so this audit cannot verify that each narrative exactly reproduces an original complaint.

No packet was edited. Proposed changes are separate in `PILOT_PROPOSED_CORRECTIONS.md`.

## Packet integrity

Both reviewer packets have the same eight neutral IDs, in the same order, and exact matching narrative and relevant-fact fields. Each packet contains only the case ID, narrative, relevant facts, and blank annotation fields. Gold/proposed-provision fields are null; candidate gold labels remain empty. The packets contain no source-caption, court-name, FIR-detail, URL, source-section, or retrieval-prediction fields. However, the narratives for `PILOT-003`, `PILOT-004`, and `PILOT-008` explicitly refer to “the judgment/source judgment.” These are source-meta references and are not complaint allegations; see proposed corrections. `PILOT-004` also mentions generically that a cross-FIR was registered, as required by the source update; no number is present. `PILOT-011` does not expose the source’s FIR/charge-sheet/cognizance section chronology.

The addendum’s corrected narrative text was copied exactly for each active case. Reviewer packets remain separate files. Their blank state is not an annotation agreement.

## Case-level fidelity findings

| Case | Comparison to restricted source summary | Finding and action | Decision |
|---|---|---|---|
| PILOT-001 | The narrative now includes two initial people, two more joining, restraint, the left-ear strike, separate taking of phone and bag, and departure. These match the corrected addendum summary. | Material sequence is present; no obvious added fact. Ear injury is retained. | Ready for reviewer sharing, subject to common privacy review. |
| PILOT-002 | Payment to intermediary, bag represented as gold, later motorcycle snatching, and departure of participants are present. The source summary specifies ₹11 lakh and the corrected packet retains it. | Amount is retained by user-directed decision as potentially material; no unrelated financial details were added. Privacy review remains required. | Ready for reviewer sharing after privacy review. |
| PILOT-003 | Initial intervention, alleged firing, and abdominal injury are in the packet. CCTV and hospital/judicial context are retained only in restricted source context. | Complaint narrative no longer states CCTV availability or what the complainant knew about it. | Ready for reviewer sharing. |
| PILOT-004 | Family property dispute, door/lock attempt, threats, hammer assault, later shop assault, participant roles and sequence remain in the packet. Medical collection and cross-FIR information are preserved separately in restricted context. | Complaint narrative is separated from subsequent medical/procedural context; the cross-FIR caveat was not deleted from internal records. | Ready for reviewer sharing after privacy review. |
| PILOT-005 | Source summary includes a shooting, death, and complex later gang-rivalry investigation; this record is deferred. | No reviewer packet. Reserve as requested for a later complex-case batch. | Exclude from current pilot. |
| PILOT-006 | Discovery-time tampered shutter and missing ₹10 lakh remain in the packet. Fingerprints, seized iron rod, crime-team activity, later CCTV and recoveries are in restricted timeline fields. | Packet is limited to discovery-time information; investigation material is not shown to annotators. | Ready for reviewer sharing after privacy review. |
| PILOT-007 | Brief household-employment/theft summary matches the order summary, but the source notes say date, missing articles, sequence, and complaint-time facts are absent. | Deferred pending fuller theft complaint/FIR. No reviewer packet. | Exclude from current pilot. |
| PILOT-008 | Packet contains the online complaint about an allegedly unauthorized ₹95 lakh transfer by unknown persons. Phone compromise and impersonation mechanisms are in restricted investigation context only. | Later investigation is not shown to annotators. No account number, IFSC, phone number, or company name is exposed. Privacy review remains required for the distinctive amount. | Ready for reviewer sharing after privacy review. |
| PILOT-009 | The short will-forgery allegation matches the judgment summary, which lacks details of creation/alteration. | Deferred pending original complaint/FIR and legal review of the succession context. No reviewer packet. | Exclude from current pilot. |
| PILOT-010 | The corrected narrative preserves the initial stone blow, departure by motorcycle, later stop by three people, sticks/bricks assault, head injury, death, and surviving complainant reporting to police. | The incident sequence and allegations are materially represented. Preserve injury and death facts; they are not removable merely because sensitive. | Ready for reviewer sharing, subject to sensitive-case/privacy review. |
| PILOT-011 | Buffalo-grazing context, abuse, objection, alleged assault/threats, and injuries to both people match the source summary. | No section chronology or court case details are exposed. The son relationship is source-derived and may be identifying in context; retain pending human privacy review. | Ready for reviewer sharing, subject to common privacy review. |

## AI preliminary file isolation

The separate AI preliminary file covers the eight active IDs and contains proposed BNS candidates, legal reasoning, case captions, and a statutory URL. It is not an independent annotation and was not used to evaluate narrative fidelity. Keep it inaccessible to annotators until both submissions are locked; preferably preserve it as a separately access-controlled research artifact. Its proposed sections are not gold labels.

## Overall conclusion

The five corrections were applied to staged files, validated, then promoted to both packets. `PILOT-002` now retains ₹11 lakh under the user-directed decision, subject to privacy review. `PILOT-003` removes CCTV/judgment observations from the complaint narrative; `PILOT-004` separates later medical and cross-FIR context; `PILOT-006` separates discovery-time facts from post-report investigation; and `PILOT-008` separates the online complaint from later phone-compromise/impersonation findings. Restricted source context preserves the moved facts without exposing them to annotators. The source mapping continues to retain source-section chronology only as internal, non-gold data.

Post-correction validation confirms eight cases in each packet, identical neutral IDs/narratives/facts, blank annotation fields, and no source metadata, source-reported section tokens, or post-investigation details in the reviewer packets. No legal annotation was made. Original FIR absence still limits source-to-complaint verification for all cases. Privacy review remains required before sharing, especially for distinctive monetary amounts and sensitive incidents.
