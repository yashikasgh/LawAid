# Narrative fidelity audit — Step 3H v2

Audit date: 2026-12-30 UTC. This report describes the v2 packet files only. The existing `PILOT_NARRATIVE_FIDELITY_AUDIT.md` remains a historical pre-Step-3E record; its stale observations are not treated as current v2 findings.

## Scope and checks

Compared v2 packet narratives and relevant-fact arrays, verified the eight intended neutral IDs in the same order, and checked all annotation fields are blank. Compared v1 and v2 case-wise for requested edits and checked the restricted source mapping locally for approved complaint-time boundaries. No source identity, caption, URL, FIR detail, court detail, source-reported section, or AI prediction is reproduced here. The source mapping, source manifest, candidate dataset, and v1 packet files were not modified.

Both v1 packet hashes remain `45a045f17957d8fe55da43a3ae155ab82d3f7caf82155350bb6424467940bf7f`; both v2 packet hashes are `d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a`. V2 hashes match, confirming byte-identical reviewer packets.

## Case-level fidelity results

| Case | V2 fidelity result | Review note |
|---|---|---|
| PILOT-001 | Commute phrase generalized. | Participant count, demand, restraint, injury location, separate items, and event order retained. |
| PILOT-002 | Country and kinship wording generalized; car-approach detail removed from narrative and facts. | Exactly ₹11 lakh, offer, handover, represented bag contents, motorcycle and two alleged snatchers, snatching, and departure sequence retained. Amount and combination remain for review. |
| PILOT-003 | Neighbour and return-home details generalized/removed. | Argument, intervention, firearm allegation, and abdominal injury retained. No later CCTV, hospital, or judicial observations were introduced. |
| PILOT-004 | Floor-specific premises and nearby-shop wording generalized. | Two episodes and order retained; brother, door/lock allegation, hammer, group involvement, assault, and threats retained. No later medical or cross-FIR context was introduced. |
| PILOT-006 | Premises/time wording generalized. | Shop-owner and employee roles, tampered entrance shutter, discovery sequence, drawer, and exactly ₹10 lakh retained. No later investigation details introduced. |
| PILOT-008 | Organization and role wording generalized. | Exactly ₹95 lakh, organizational account, alleged lack of authorization, unknown persons, and online complaint retained. No later phone-compromise or impersonation mechanism added. |
| PILOT-010 | Acquaintance, upper-floor, and distance wording generalized. | Stone strike, head injury, motorcycle, later interception, exactly three people, sticks/bricks, both victims, death, and reporting sentence retained in order. Restricted sensitive case. |
| PILOT-011 | Unchanged from v1. | Relationship, livestock, grazing context, objection, group conduct, threats/assault, and injuries to both remain; proposed substitutions await qualified review. |

No changed wording converts an allegation into a finding. V2 contains no annotations, BNS provisions, source identifiers, AI predictions, URLs, captions, court names, or FIR numbers. The three deferred cases are absent. Candidate dataset validation remains structurally valid with 8 records, no adjudicated cases, and unassigned splits.

## Limits and sharing status

Original FIRs were not separately obtained. Narrative fidelity is fidelity to approved judgment-derived summaries and the complaint-time boundaries recorded in the restricted mapping, not a claim that the text is a verbatim FIR. Exact financial amounts and rare event combinations remain potentially identifying. V2 remains pseudonymized, not demonstrated anonymous.

Provisional handling: PILOT-001 and PILOT-003 conditional for controlled external annotation after privacy-custodian approval; PILOT-002, PILOT-004, PILOT-006, and PILOT-008 restricted pending legal/privacy review; PILOT-010 and PILOT-011 restricted sensitive cases with no external-sharing approval. Overall status is **HOLD**; no case is approved for immediate sharing.

## Validation results

- Step 3H packet tests: **5 passed**.
- Existing blinded pilot packet tests: **7 passed**.
- Full evaluation suite: **71 passed**.
- AI security suite: **18 passed**.
- Retrieval suite: **60 passed, 8 subtests passed**.
- `compileall evaluation`: **passed**.
- Candidate dataset validator: **valid**, 8 records, 0 errors.
