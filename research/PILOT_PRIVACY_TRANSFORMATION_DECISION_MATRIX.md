# Step 3G — Privacy transformation decision matrix

**Purpose:** case-wise planning only. This report proposes wording and handling decisions; it does not apply them. No existing packet, candidate record, source file, or restricted mapping was changed. No gold label or annotation was created, and no public-record reverse lookup was performed.

The restricted source mapping was consulted locally to check complaint-time boundaries and whether later context is already separated. This report does not reproduce source identities, captions, URLs, FIR details, court details, source-reported sections, or AI predictions. The original FIR was not separately obtained for these cases, so the source-backed summaries do not establish verbatim complaint wording for every case.

## Recommendation key

- **A — Candidate for controlled external annotation after transformation and approval.** Only after a legal reviewer confirms the transformed narrative preserves all provision-relevant facts and a privacy custodian accepts residual re-identification risk.
- **B — Candidate for restricted-access annotation only.** Keep access limited to approved, trained reviewers under confidentiality and no-redisclosure controls while material facts or distinctive combinations remain.
- **C — Exclude from the external pilot.** Use if no transformation can reduce the risk without distorting legally material facts, or if secure handling cannot be assured.

“Essential”, “generalisable”, and “non-essential” are research-planning classifications, not legal conclusions. Any amount, relationship, injury, or sequence that may affect a provision or threshold requires qualified legal review before changing it.

## Case-wise decision summary

| Case | Step 3F risk | Proposed handling decision | Dataset-level recommendation | Main condition |
|---|---|---|---|---|
| PILOT-001 | Medium | Generalise commute context; retain incident sequence | **A** | Privacy and legal review accepts remaining sequence risk |
| PILOT-002 | High | Generalise country/relationship/travel wording; exact amount is a hold point | **B** | Legal reviewer resolves amount-threshold relevance; custodian approves residual risk before any external use |
| PILOT-003 | Medium | Generalise neighbour relationship; retain firing and injury facts | **A** | Legal and privacy review accepts the rare firearm-injury combination |
| PILOT-004 | High | Generalise premises/relationship/location descriptors; preserve two-episode sequence | **B** | Legal review confirms no property/relationship element is lost; custodian approves residual family-event linkage risk |
| PILOT-006 | High | Generalise premises wording; exact amount is a hold point | **B** | Legal reviewer resolves amount-threshold relevance; approved amount band, if any, is documented |
| PILOT-008 | High | Generalise organization/role wording; exact amount is a hold point | **B** | Legal reviewer resolves amount-threshold relevance and custodian approves residual transaction-pattern risk |
| PILOT-010 | High | Generalise upper-floor and travel-distance details; preserve fatal event sequence | **B** | Sensitive-case review; legal and privacy approval; retain restricted access if sequence remains identifying |
| PILOT-011 | High | Generalise kinship and animal type only if legally safe | **B** | Legal reviewer approves relationship/animal generalisation; sensitive rural-context review |

These recommendations are conservative. **B** is not authorization to share broadly; it means restricted annotation may be considered after review. **A** is not a declaration of anonymity. If case-specific controls cannot be maintained, move the case to **C**.

## Detailed case-wise transformation plan

### PILOT-001 — Medium risk; recommendation A

**Risk cluster 1: commute and distinctive sequence.** Current detail: returning home from work; two people stop and demand a mobile phone; two more join and hold the complainant; one strikes near the left ear while others take the phone and bag.

- **Why it may identify:** the commute context plus a four-person sequence, an ear strike, and two separately taken items may align with a public incident narrative.
- **Legal materiality and class:** restraint, force, injury, number/participation, and distinct property-taking are **potentially essential** to distinguishing provisions. “Returning home from work” is **non-essential** unless an annotator is specifically assessing location/context.
- **Minimal wording example:** “While travelling, a complainant was stopped by two people who demanded his phone. When he resisted, two more people joined and held him. One struck him near the left ear while others took his phone and bag.”
- **Fidelity impact:** changes only the non-specific travel context; does not alter the sequence, force, injury, participant count, or items. A lawyer should confirm that the commute detail is not an element for the intended annotation task.
- **Expected effect:** privacy benefit **small to moderate**; utility impact **low** if the commute is not legally relevant. The remaining sequence can still be distinctive, leaving residual **low-to-medium** risk rather than eliminating it.
- **Decision:** **Generalise** the commute; **retain** the alleged actions and sequence. Proposed wording is not applied.

### PILOT-002 — High risk; recommendation B

**Risk cluster 1: exact amount and alleged transaction.** Current detail: ₹11 lakh carried and handed over for a bag said to contain gold.

- **Why it may identify:** the exact amount paired with the unusual alleged gold transaction is a strong public-record search key.
- **Legal materiality and class:** the amount is **material and potentially essential** if a value threshold or amount-sensitive provision is relevant; exactness is not assumed to be dispensable.
- **Minimal wording example:** only after legal approval, “carrying a substantial sum” or a legally approved range. Do not choose a range until an expert checks every potentially relevant threshold.
- **Fidelity impact:** generalising would remove exact loss/value information and could change legal classification. If the amount is material, retain it only in restricted annotation or exclude the case from external annotation.
- **Expected effect:** broad wording could provide **moderate** privacy benefit. Utility impact could be **high** if amount thresholds or valuation matter. With exact amount retained, expected privacy benefit is **none** for this key; residual risk remains **high**.
- **Decision:** **Restrict** pending a documented legal threshold decision. Do not replace the amount merely for privacy without that decision.

**Risk cluster 2: cross-border gold offer, intermediary, and bag.** Current detail: an offer of lower-priced gold from Nepal, meeting an intermediary, handing over money for a bag said to contain gold, followed by a motorcycle snatching.

- **Why it may identify:** the country, alleged bargain, intermediary, and later snatching form a rare, memorable combination.
- **Legal materiality and class:** the offer and handover are **material** to the alleged transaction; the country name is **generalisable** if the cross-border representation remains sufficient. The snatching sequence and bag are **potentially essential** to understanding the alleged conduct.
- **Minimal wording example:** “A friend said gold could be obtained from abroad at a lower price. The complainant met an intermediary and handed over money for a bag said to contain gold.” Keep the later snatching sentence and participant actions unchanged unless separately reviewed.
- **Fidelity impact:** replaces a country name with a broader accurate category, without changing the allegation. It reduces geographical specificity, but may remove context relevant to the alleged representation; legal reviewer must confirm.
- **Expected effect:** **moderate** privacy benefit; **low-to-moderate** utility impact. Residual risk remains **medium-to-high** because the transaction and snatching combination is unusual.
- **Decision:** **Generalise** the country only after legal review; **retain** offer/handover/snatching chronology.

**Risk cluster 3: relative, car, motorcycle, and departures.** Current detail: a relative accompanies the complainant; they walk toward his car; two motorcycle-borne people allegedly snatch the bag; the intermediary and relative flee.

- **Why it may identify:** participant roles and vehicle/exit details add searchable specificity when combined with the transaction.
- **Legal materiality and class:** the relative’s exact kinship and movement toward a car are **generalisable or non-essential**; the alleged snatching and distinct participants’ departures are **material** to the event sequence. Motorcycle and participant count may be **material** and should not be erased without review.
- **Minimal wording example:** “The complainant travelled with another person. After the handover, two people on a motorcycle allegedly snatched the bag. The intermediary and accompanying person left.”
- **Fidelity impact:** removes precise kinship and the car approach, retaining the handover-to-snatching order and flight. It should not change the alleged conduct if a legal reviewer confirms those removed facts are not relevant.
- **Expected effect:** **small-to-moderate** privacy benefit; **low** utility impact. Residual event pattern remains distinctive.
- **Decision:** **Generalise** relationship/travel detail; **retain** the snatching and departure sequence.

### PILOT-003 — Medium risk; recommendation A

**Risk cluster: neighbour relationship, intervention, firearm, and abdominal injury.** Current detail: the complainant returns home, sees two neighbours arguing, intervenes, and one allegedly fires, injuring the complainant’s abdomen.

- **Why it may identify:** firearm injury during an intervention is an uncommon event combination; “neighbours” and the return-home context add local relationship and context.
- **Legal materiality and class:** alleged firing, intervention, and injury are **potentially essential**. The exact neighbour relationship and return-home context are **generalisable**. Abdomen location is **material** to injury description but may be safely broadened only with legal/medical review.
- **Minimal wording example:** “While returning, a complainant saw two people arguing and tried to intervene. One allegedly fired at him, causing an injury to his abdomen.” This removes the relationship label while retaining all event facts. A further broadening of the injury should not occur without a legal reviewer.
- **Fidelity impact:** changing “neighbours” to “people” removes relationship detail but not the event sequence. Removing “returning home” could slightly reduce setting context. The injury and firearm allegation remain unchanged.
- **Expected effect:** **small** privacy benefit; **low** utility impact. Residual risk remains **medium** because the firearm injury is distinctive.
- **Decision:** **Generalise** relationship wording; **retain** alleged firearm and injury facts. Controlled external annotation is conditional on privacy approval.

### PILOT-004 — High risk; recommendation B

**Risk cluster 1: family dispute and shared building/floors.** Current detail: ongoing family dispute over use of floors in a shared building.

- **Why it may identify:** family/property disputes involving a shared multi-floor building can be recognizable locally and become more distinctive with the later assault sequence.
- **Legal materiality and class:** dispute and access/property context are **material**; floor-specific detail is **generalisable** if no precise property boundary or place element is needed.
- **Minimal wording example:** “An ongoing family dispute concerned the use of shared premises.”
- **Fidelity impact:** removes floor-level specificity but preserves family and shared-premises context. Could affect legal interpretation of possession/access; legal reviewer must confirm.
- **Expected effect:** **small-to-moderate** privacy benefit; **low-to-moderate** utility impact. Residual risk remains **medium-to-high**.
- **Decision:** **Generalise** only after legal review.

**Risk cluster 2: door/lock attempt, brother, hammer, abuse and threats.** Current detail: relatives allegedly try to break a door and lock; after challenge, they abuse/threaten the complainant and assault his brother with a hammer.

- **Why it may identify:** the weapon and linked family participants combine into a distinctive episode. A specific close relationship can narrow a public-record match.
- **Legal materiality and class:** alleged damage/entry conduct, threats, assault, and hammer use are **potentially essential**. “Brother” is **generalisable** to “family member” only if a relationship-specific element is not relevant.
- **Minimal wording example:** “When challenged, the relatives allegedly abused and threatened the complainant and assaulted another family member with a hammer.”
- **Fidelity impact:** preserves challenge, speech/threat, victim role, weapon, and sequence; loses the exact sibling relationship. That relationship may change legal interpretation, so this wording must not be used absent lawyer confirmation.
- **Expected effect:** **small-to-moderate** privacy benefit; **potentially material** utility loss if kinship matters.
- **Decision:** **Generalise** the relationship only if legally safe; otherwise **restrict**.

**Risk cluster 3: second event at a nearby shop and group assault/threats.** Current detail: dispute continues at a nearby shop; several relatives allegedly assault the complainant and other family members and threaten them against reporting.

- **Why it may identify:** a two-location, multi-episode family incident with a commercial second location is distinctive.
- **Legal materiality and class:** separate episode, participants, assault, and threats are **material**; “nearby shop” is **generalisable** if exact type/proximity is not legally relevant.
- **Minimal wording example:** “Later, the dispute continued at another location, where several relatives allegedly assaulted the complainant and family members and threatened them against reporting the incident.”
- **Fidelity impact:** preserves temporal order, participants, actions, and reporting-related threat; removes business type and proximity. Confirm no legal issue depends on location or premises type.
- **Expected effect:** **moderate** privacy benefit across the combination; **low-to-moderate** utility impact. Sequence remains distinctive, so residual risk stays **medium-to-high**.
- **Decision:** **Generalise** the second location; **restrict** the case if the combined sequence remains identifying.

### PILOT-006 — High risk; recommendation B

**Risk cluster 1: exact ₹10 lakh amount.** Current detail: ₹10 lakh was found missing from a drawer.

- **Why it may identify:** the exact amount plus the entry/discovery method is a strong lookup key.
- **Legal materiality and class:** amount is **material and potentially essential** for value-sensitive provisions/thresholds; do not alter it until reviewed.
- **Minimal wording example:** after legal approval only, “a legally reviewed range of cash” or “a substantial sum.” Do not invent a range or use a band that crosses a legal threshold.
- **Fidelity impact:** could remove relevant value and change legal classification. If no safe band exists, retain exact value only for restricted reviewers or exclude externally.
- **Expected effect:** if replaced safely, **moderate** privacy benefit; possible **high** utility impact. If retained, risk remains **high**.
- **Decision:** **Restrict** pending legal threshold review.

**Risk cluster 2: shop owner/employee, shutter tampering, morning opening, drawer.** Current detail: an employee discovers the tampered shop shutter while opening in the morning; cash in a drawer is missing.

- **Why it may identify:** exact discovery mechanics and premises type compound the amount key.
- **Legal materiality and class:** tampering/entry and discovery order are **potentially essential**; shop/premises type and exact “morning” timing are **generalisable**. Employee role is **material** to how discovery occurred but not necessarily an offence element.
- **Minimal wording example:** “A worker found the entrance shutter tampered with when opening commercial premises. On checking, cash kept in a drawer was missing.”
- **Fidelity impact:** broadens business type and removes exact time-of-day while preserving discovery sequence and alleged entry/tampering. The change may affect inference about timing/opportunity but does not invent a time; confirm with legal reviewer.
- **Expected effect:** **small-to-moderate** privacy benefit; **low-to-moderate** utility impact. Amount and entry sequence remain a distinctive combination, so residual risk is **medium-to-high**.
- **Decision:** **Generalise** premises/time if legally safe; **retain** tampering and discovery facts.

### PILOT-008 — High risk; recommendation B

**Risk cluster 1: exact ₹95 lakh transfer and organizational account.** Current detail: ₹95 lakh allegedly transferred without authorization from a company bank account by unknown people.

- **Why it may identify:** exact amount and corporate-account transfer is a highly searchable transaction pattern.
- **Legal materiality and class:** unauthorized transfer and loss amount are **material**; amount may be **essential** if any value threshold is relevant. The company type is **generalisable**.
- **Minimal wording example:** only after legal review: “A complainant reports that a substantial amount was allegedly transferred without authorization from an organization’s bank account by unknown persons.” Do not substitute a range without threshold review.
- **Fidelity impact:** removes exact amount and company specificity, which could change classification or conceal a value-dependent distinction. “Organization” is a broad category supported by “company”; no authority/role should be added unless source-supported.
- **Expected effect:** **moderate** privacy benefit if the exact amount is safely generalized; potentially **high** utility impact if amount matters. Residual risk becomes **medium**, not zero.
- **Decision:** **Restrict** until legal review resolves amount; generalize organization wording if approved.

**Risk cluster 2: director role and online complaint.** Current detail: a company director filed an online complaint about the transfer.

- **Why it may identify:** a senior role plus a highly specific transaction narrows the possible organization/case; the online-complaint procedural fact can help match the record.
- **Legal materiality and class:** the complaint is **material** to the source/complaint-time account. “Director” is **generalisable** to “complainant”; the online channel is potentially **non-essential** to offense classification but may be material to complaint provenance.
- **Minimal wording example:** “The complainant filed an online complaint about the transfer.” If the channel is not relevant to annotation, a further version could say “The complainant reported the transfer.”
- **Fidelity impact:** the first version retains the complaint channel; the second removes channel specificity but not the report. Do not add that the complainant was authorized unless independently supported.
- **Expected effect:** **small-to-moderate** privacy benefit; **low** utility impact for provision retrieval, subject to research question. Residual risk remains tied to amount and transfer.
- **Decision:** **Generalise** director role; retain complaint/report fact. Restrict until amount decision is complete.

No compromised-phone, impersonation, or later investigative mechanism should be added. Those facts remain restricted and are not established as part of the original online complaint from the available source material.

### PILOT-010 — High risk; recommendation B

**Risk cluster 1: mutual acquaintance, upper floor, and initial stone blow.** Current detail: complainant and friend visit a mutual acquaintance; a person from an upper floor allegedly strikes the friend’s head with a stone.

- **Why it may identify:** a distinctive initial assault setting and weapon precede an unusual fatal sequence.
- **Legal materiality and class:** initial blow and head injury are **potentially essential** to distinguish sequence and injury. “Mutual acquaintance” and “upper floor” are **generalisable** if setting/position is not a legal element.
- **Minimal wording example:** “The complainant and a friend visited a person they knew. During an argument, someone at the location allegedly struck the friend on the head with a stone.”
- **Fidelity impact:** retains acquaintance visit, argument, actor, head strike, and stone; removes exact relationship and vertical location. No later finding is introduced. Legal reviewer must confirm the setting/position is not material.
- **Expected effect:** **small-to-moderate** privacy benefit; **low** utility impact. Residual risk remains **high** because of the fatal later sequence.
- **Decision:** **Generalise** setting details; **retain** the initial assault.

**Risk cluster 2: motorcycle departure, short distance, three attackers, sticks/bricks, and two victims.** Current detail: after travelling a short distance on a motorcycle, three people stop both and assault them with sticks and bricks.

- **Why it may identify:** mode of travel, short-distance interception, exact group count, and multiple weapons create a rare sequence.
- **Legal materiality and class:** later interception, participants, victims, and means are **potentially essential**. Exact travel distance is **non-essential/generalizable**. Motorcycle may be **generalisable** only if the mode of escape is not material.
- **Minimal wording example:** “They left, and later three people stopped them and assaulted both with sticks and bricks.”
- **Fidelity impact:** preserves the order, number, victims, and alleged weapons, but removes motorcycle and proximity. The gap “later” must not imply a different timeline; verify with the source summary before use.
- **Expected effect:** **moderate** privacy benefit; **low-to-moderate** utility impact. The rare fatal sequence keeps residual risk **high**.
- **Decision:** **Generalise** travel/proximity only after fidelity review; otherwise **restrict**.

**Risk cluster 3: head injury, later death, and surviving complainant reporting to police.** Current detail: friend suffers a head injury and later dies; surviving complainant goes to police.

- **Why it may identify:** fatal outcome is sensitive and highly distinctive, especially with the preceding sequence.
- **Legal materiality and class:** injury and death are **essential** to the relevant legal analysis; do not generalize severity or remove the outcome. Reporting to police is **non-essential** for many provision-classification tasks, though relevant to procedural chronology.
- **Minimal wording example:** preserve “The friend suffered a head injury and later died.” If the study does not evaluate reporting behavior, omit only the final “went to the police” sentence after confirming it is not a target fact.
- **Fidelity impact:** removing the reporting sentence does not change alleged assault sequence or outcome; removing/modifying death or injury would change severity/classification and is not recommended.
- **Expected effect:** removing procedural detail provides **small** privacy benefit and **low** utility loss. Keeping death retains **high** residual sensitivity and re-identification risk.
- **Decision:** **Retain** injury/death; consider removing procedural sentence; **restrict** access. If secure restricted review is unavailable, recommend **C — exclude from external pilot**.

### PILOT-011 — High risk; recommendation B

**Risk cluster 1: son, buffaloes, and grazing context.** Current detail: complainant and son take buffaloes to a grazing area.

- **Why it may identify:** exact kinship, animal type, and rural activity can be recognizable to local readers and searchers.
- **Legal materiality and class:** relationship and livestock context are **generalisable**, but legal relevance must be checked. The relationship may matter to a legal theory; do not presume otherwise.
- **Minimal wording example:** “A complainant and a family member were taking livestock to graze.”
- **Fidelity impact:** preserves accompaniment and grazing activity while broadening relationship and animal type. It could alter legal meaning if kinship or animal type matters; require counsel confirmation.
- **Expected effect:** **moderate** privacy benefit; **low-to-moderate** utility impact. Residual risk remains **medium-to-high** because of the incident sequence.
- **Decision:** **Generalise** only after legal approval; otherwise retain under restricted access.

**Risk cluster 2: group abuse after objection, assault/threats, injuries to both.** Current detail: a group abuses them, complainant objects, members allegedly assault and threaten both, and both are injured.

- **Why it may identify:** paired with the rural grazing context and family relationship, the two-victim sequence is distinctive.
- **Legal materiality and class:** objection, alleged abuse, assault, threats, and injury to both are **potentially essential**. Do not remove the second victim or injury fact to gain privacy.
- **Minimal wording example:** preserve the current sequence, using the generalized participants from cluster 1: “After the complainant objected, members of the group allegedly assaulted and threatened both. Both sustained injuries.”
- **Fidelity impact:** keeps actors, objection, acts, and two injured people. Do not introduce additional intent, injury severity, or relationship details.
- **Expected effect:** little direct benefit from wording changes; utility remains high. The combination keeps residual risk **medium-to-high**.
- **Decision:** **Retain** conduct facts, **restrict** access; if local re-identification concerns cannot be accepted, use **C — exclude from external pilot**.

## Dataset-level safeguards and unresolved questions

- Both reviewer packets currently match and remain blank; this plan makes no edits. The candidate file contains source/family identifiers and source provenance and is not a reviewer export. Keep it, the source manifest, restricted mapping, source intake/addendum, held/deferred files, and AI preliminary artifact out of reviewer bundles.
- Preserve complaint-time perspective. The source mapping marks investigation context separately for cases where available; never move those later findings into packet narratives as a privacy workaround or as annotation facts. The lack of separately obtained original FIRs remains a fidelity limit.
- Exact amounts require provision-by-provision threshold review before banding. Do not invent bands or round values. Preserve injuries, death, force, participant roles, and event order unless an expert documents why a broader description preserves legal meaning.
- Generalization reduces some search keys but cannot guarantee anonymity. Stable neutral IDs remain re-linkable through the restricted mapping. Do not publish the mapping or distribute candidate records.
- No AI preliminary prediction and no source-reported section is evidence for a gold label. Annotation must remain independent and human-led.

Open decisions: (1) amount thresholds in PILOT-002/006/008; (2) whether PILOT-004 relationship and premises details affect legal classification; (3) whether PILOT-010 travel/setting facts are needed while preserving the fatal sequence; (4) whether PILOT-011 kinship and livestock type are material; (5) whether the institution can provide restricted access, no-redisclosure terms, and secure return/deletion; and (6) who accepts residual public-record re-identification risk.

## Reviewer-sharing requirements

1. Obtain written legal review of each proposed transformation and its provision/threshold impact.
2. Obtain privacy-custodian approval for each case, including residual risk after any transformation.
3. Keep cases recommended B in a restricted environment with named reviewers, confidentiality/no-search instructions, no onward sharing, and controlled retention. Do not send them as ordinary email attachments or a public repository bundle.
4. Use only packet-format exports for reviewers. Exclude candidate dataset, source manifest, mapping, intake/addendum, source sections, AI preliminary file, and all deferred/held records.
5. Preserve both reviewer submissions independently; re-check exact narrative/fact parity, blank labels, source leakage, and complaint-time perspective after any separately authorized transformation.
6. If secure access or safe legal generalization is unavailable, do not externally share the affected case. For PILOT-010 and PILOT-011, exclude from the external pilot if their sensitive fact combination cannot be safely controlled.

**Final status:** This is a decision plan only. No transformation has been applied. No case is approved for immediate sharing, and no generalization here establishes that the pilot is anonymous.
