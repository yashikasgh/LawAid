# Pilot privacy audit

Audit timestamp: 2026-12-30 14:34 UTC. Scope: both eight-case blinded packets, readiness report, source manifest, restricted source mapping, and the separate AI preliminary review file. Packet contents were read only; no packet was edited.

## Findings

### Direct identifiers

The eight packet narratives contain no personal names, phone numbers, emails, street addresses, bank-account numbers, IFSC codes, or transaction identifiers. No named employer, company, or organization is present. References such as “company director,” “shop owner,” “neighbours,” and “mutual acquaintance” are generic roles, not direct identifiers. The source mapping has actual case captions, source URLs, courts, FIR details, and source-section mentions; it is access-restricted and must not be distributed with packets.

### Indirect identification and sensitive facts

Several fact patterns are distinctive despite anonymization: the ₹11 lakh Nepal-gold transaction (source summary; packet currently says “a large amount”), ₹10 lakh shop loss, ₹95 lakh company transfer, a cross-FIR family dispute, a firearm injury, and an assault followed by death. These amounts and events can be legally relevant; do not remove them automatically. The exact financial amounts may also make public judgments easier to identify. `PILOT-010` includes a death and head injury; `PILOT-011` identifies a father/son relationship; `PILOT-004` includes family relationships, a shared building, and a cross-FIR. These are sensitive or distinctive but may be material. A privacy/legal custodian must decide whether the research value justifies sharing each detail.

No unnecessary street address, police-station name, company name, personal contact detail, or named individual appears in the packets. “Nepal,” “nearby shop,” and “upper floor” are source-derived context; Nepal is a specific country reference but is part of the alleged representation. It should be reviewed for indirect identification along with the associated amount.

### Separate AI preliminary review file

`evaluation/datasets/ai_preliminary_review/lawaid_ai_preliminary_annotation_8case_pilot.jsonl` is present. It contains case captions, proposed BNS candidates, legal reasoning, missing-fact analysis, and a statutory source URL. Its gold/adjudicated fields are null and its origin is marked AI-assisted preliminary issue spotting, but the file can still contaminate independent annotation. **At the Step 3D audit snapshot**, it was not git-ignored and appeared as an untracked repository file; its ACL inherited a Modify entry for an unresolved SID. Step 3E later found it staged as a new Git-index entry, then removed it from the index, added ignore rules, and restricted its ACL (see the remediation section below). It was not used as evidence in the Step 3D audit. The audit does not validate its legal analysis.

## Reproducibility snapshot

SHA-256 at audit time:

- `annotator_1.jsonl`: `de0f64fa0c973829e9f5b82c62a3ce6cc001d6913685ace929a3ee471a14b2ea`
- `annotator_2.jsonl`: `de0f64fa0c973829e9f5b82c62a3ce6cc001d6913685ace929a3ee471a14b2ea`
- AI preliminary review file: `f4b65894713589fdd78b4edb0af14f74141b9a1b551d02d9c82115f449550888`

The packet hashes match, as expected for two separately stored, initially identical blank reviewer packets. Exact packet/field comparisons and the existing packet tests were used; no model or legal prediction was used.

## Case-level privacy decisions

| Case | Privacy finding | Decision |
|---|---|---|
| PILOT-001 | No direct identifiers. Ear injury and participant roles are relevant. | Ready for reviewer sharing, subject to the common pre-distribution privacy review. |
| PILOT-002 | No direct identifiers. Nepal and the distinctive ₹11 lakh cash/gold transaction may identify the source. | Ready for reviewer sharing only after privacy review accepts the retained amount; the amount was retained because it may be material. |
| PILOT-003 | No direct identifiers. Firearm and abdominal injury are sensitive but material; “neighbours” is generic. | Ready for reviewer sharing after CCTV/judicial context was moved to restricted source context; retain injury facts. |
| PILOT-004 | No names or exact address. Family dispute, brother, shared building, and nearby shop are potentially identifying and sensitive. | Ready for reviewer sharing after medical/cross-FIR context was separated; privacy review must consider the remaining distinctive family facts. |
| PILOT-005 | Deferred complex death case; no packet. | Exclude from current pilot; retain restricted source record. |
| PILOT-006 | No direct identifiers. ₹10 lakh and shop context may be identifying but the amount and entry facts may matter. | Ready for reviewer sharing after post-report activity was moved to restricted timeline; privacy review must consider amount and source distinctiveness. |
| PILOT-007 | Deferred; no packet. | Exclude from current pilot pending fuller complaint/FIR. |
| PILOT-008 | No account/IFSC/phone/company name is exposed. ₹95 lakh and a specific alleged corporate transfer are highly distinctive. | Ready for reviewer sharing only after privacy review accepts the amount; later investigation was moved to restricted context. |
| PILOT-009 | Deferred; no packet. | Exclude from current pilot pending original complaint/FIR. |
| PILOT-010 | No names or exact location. Serious injury and death are sensitive; initial stone blow and subsequent assault are material. | Ready for reviewer sharing, subject to sensitive-case/privacy review; preserve the sequence and injury/death facts. |
| PILOT-011 | No names or exact location. Son relationship, threats, and injuries are potentially identifying in a rural setting and legally relevant. | Ready for reviewer sharing, subject to common privacy review; retain relationship and injury facts unless a human reviewer identifies a concrete risk. |

“Ready” is a packet-level decision, not a waiver of secure distribution or informed reviewer handling. The internal source mapping and AI preliminary review remain outside reviewer materials.

## Step 3E remediation status

The five identified corrections were applied to both packets after protected backups and staged validation. `PILOT-002` now retains ₹11 lakh as potentially material, with no unrelated account/contact/transaction identifiers. `PILOT-003`, `004`, `006`, and `008` now keep complaint-time facts in the reviewer packet and place CCTV/judicial observations, cross-FIR/medical context, post-report collection/seizure activity, and later cyber-investigation findings in restricted source-context fields. Sensitive incident facts were not stripped merely because they may be identifying.

The AI preliminary file remediation is complete locally: the file remains on disk, was removed from the Git index, and both its exact path and containing directory are git-ignored. GitHub’s read-only path-history query returned no commits for the path; the file was absent on all six advertised remote branches. There is no evidence of prior push to the configured remote. The local remote query does not rule out forks, deleted refs, caches, or external copies. The unresolved inherited SID was `S-1-5-21-710308276-4237425640-418761961-2593396871`; Windows local-user/profile lookup found no matching account, and SID translation failed. The entry was therefore identified as an unresolved SID from outside the enumerated local account domain, then explicitly removed. Final directory and file ACLs contain only `DESKTOP-4DSDDBO\rajse`, `NT AUTHORITY\SYSTEM`, and `BUILTIN\Administrators`.

The exact amount in `PILOT-002` and the distinctive amounts/events in `PILOT-006`, `008`, and `010` still require privacy/legal approval before external reviewer sharing. This remediation does not declare the cases anonymous or eliminate re-identification risk.

Final corrected packet SHA-256 values (Step 3E):

- `annotator_1.jsonl`: `45a045f17957d8fe55da43a3ae155ab82d3f7caf82155350bb6424467940bf7`
- `annotator_2.jsonl`: `45a045f17957d8fe55da43a3ae155ab82d3f7caf82155350bb6424467940bf7`
- AI preliminary review file, unchanged: `f4b65894713589fdd78b4edb0af14f74141b9a1b551d02d9c82115f449550888`
