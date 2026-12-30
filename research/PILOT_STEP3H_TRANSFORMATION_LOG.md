# Step 3H — Transformation log

Date: 2026-12-30 UTC. This log records the final v2 packet transformation. The original v1 packet files were not overwritten. No annotation, gold label, adjudication, or split was created. The candidate dataset, source mapping, source manifest, AI preliminary artifact, production retrieval data, and ChromaDB collections were not modified.

## Versioning and integrity

V1 paths: `evaluation/datasets/pilot_annotation/annotator_1.jsonl` and `annotator_2.jsonl`.

Protected byte-for-byte backups:

- `evaluation/datasets/pilot_annotation/backups/step3h_20261230T150700Z/step3h_v1_annotator_1.jsonl.bak`
- `evaluation/datasets/pilot_annotation/backups/step3h_20261230T150700Z/step3h_v1_annotator_2.jsonl.bak`

V2 outputs: `evaluation/datasets/pilot_annotation/annotator_1_v2.jsonl` and `annotator_2_v2.jsonl`.

| File | SHA-256 |
|---|---|
| v1 annotator 1 | `45a045f17957d8fe55da43a3ae155ab82d3f7caf82155350bb6424467940bf7f` |
| v1 annotator 2 | `45a045f17957d8fe55da43a3ae155ab82d3f7caf82155350bb6424467940bf7f` |
| v1 backup annotator 1 | `45a045f17957d8fe55da43a3ae155ab82d3f7caf82155350bb6424467940bf7f` |
| v1 backup annotator 2 | `45a045f17957d8fe55da43a3ae155ab82d3f7caf82155350bb6424467940bf7f` |
| v2 annotator 1 | `d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a` |
| v2 annotator 2 | `d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a` |

Both v1 files remain byte-identical to their protected backups and retain the original v1 hash. Both v2 files are byte-identical under the existing independent-review design. First-pass v2 drafts were preserved in the protected run backup directory before final wording correction; they are not reviewer packets.

## Case-wise changes and retained facts

| Case | Before → after wording | Details retained / rationale |
|---|---|---|
| PILOT-001 | “while returning home from work” → “while travelling”; fact field updated to “The complainant was travelling.” | Retained two initial people, phone demand, two additional people, restraint, left-ear strike, separate phone/bag taking, and order. |
| PILOT-002 | “from Nepal” → “from outside India”; “a relative” → “an accompanying person”; removed the car-approach phrase from narrative and fact field; “the relative fled” → “the accompanying person fled.” | Retained exactly ₹11 lakh, lower-price gold offer, handover, bag said to contain gold, motorcycle, two alleged snatchers, snatching, and departures. Amount and remaining combination still need legal/privacy review. |
| PILOT-003 | Removed “while returning home”; “two neighbours” → “two people.” | Retained argument, intervention, alleged firearm discharge, and abdominal injury. No severity or medical findings added. |
| PILOT-004 | “use of floors in a shared building” → “use of shared premises”; “at a nearby shop” → “at another location.” | Retained family property/access dispute, door/lock conduct, challenge, abuse/threats, hammer assault on the complainant’s **brother**, second episode/order, group involvement, and threats against reporting. Relationship was not generalized. |
| PILOT-006 | “shop shutter” and “in the morning” → “entrance shutter” and “when opening the commercial premises.” | Retained **shop owner**, employee discovery, tampering, counter/drawer, discovery sequence, and exactly ₹10 lakh. No later investigative details added. |
| PILOT-008 | “company director” → “complainant”; “company’s bank account” → “an organisation’s bank account.” | Retained exactly ₹95 lakh, alleged unauthorized transfer, unknown persons at complaint time, and online complaint. No later phone-compromise or impersonation mechanism added. |
| PILOT-010 | “mutual acquaintance” → “a person they knew”; “from an upper floor” → “at the location”; “after travelling a short distance” → “later.” | Retained initial argument and stone strike, head injury, motorcycle, later interception, exactly three people, sticks/bricks, both victims, subsequent death, and reporting-to-police sentence. Restricted sensitive case. |
| PILOT-011 | No wording change; v2 narrative and facts are identical to v1. | Retained son relationship, buffaloes, grazing context, objection, group conduct, threats/assault, and injuries to both. Proposed substitutions remain pending qualified legal review. |

All changed narratives remain complaint-time reports/allegations. No source-reported section, AI prediction, caption, court/FIR detail, URL, or source mapping identifier was included. Deferred cases PILOT-005, PILOT-007, and PILOT-009 were not added.

## Final provisional handling classification

- **PILOT-001 and PILOT-003:** conditional candidates for controlled external annotation, subject to privacy-custodian approval.
- **PILOT-002, PILOT-004, PILOT-006, and PILOT-008:** restricted-access candidates pending legal and privacy review.
- **PILOT-010 and PILOT-011:** restricted sensitive cases; no external-sharing approval.

Overall dataset status remains **HOLD**. No case is approved for immediate external sharing. These are handling recommendations, not declarations of anonymity.

## Validation and tests

- Staged v2 validation: **PASS** — 8 cases each; expected IDs; exact packet parity; blank annotation fields; no source/AI fields; required amounts and facts present; PILOT-011 unchanged; deferred cases absent; no later investigation content added.
- `evaluation/tests/test_step3h_packets.py`: **5 passed**.
- `evaluation/tests/test_blinded_pilot_packets.py`: **7 passed**.
- `evaluation/tests`: **71 passed**.
- `ai/security/tests`: **18 passed**.
- `ai/rag/retrieval/tests`: **60 passed, 8 subtests passed**.
- `python -m compileall -q evaluation`: **passed**.
- Candidate validator: **valid**, 8 records, 0 errors; no adjudicated labels required.

No Git commit or push was made. Production retrieval data and collections were untouched.

## Remaining review items

1. Qualified review of the exact amounts in PILOT-002, PILOT-006, and PILOT-008 against potentially applicable thresholds.
2. Qualified review of the brother relationship in PILOT-004 and sensitive narratives in PILOT-010 and PILOT-011.
3. Privacy-custodian acceptance of residual re-identification risk and secure reviewer handling.
4. Original FIRs were not separately obtained; judgment summaries do not establish verbatim complaint wording.

The packets remain pseudonymized research materials. This work does not establish anonymization or external-sharing approval.
