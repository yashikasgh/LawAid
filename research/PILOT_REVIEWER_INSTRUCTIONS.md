# Reviewer instructions — LawAid BNS pilot

## Status: not yet authorized

These instructions are prepared for qualified reviewers after the approval checklist is completed. The overall dataset is **HOLD**. Do not begin annotation or share these instructions with a reviewer until the coordinator records approval and provides the controlled packet. No external reviewer has been approved in this repository.

## Research objective

For each supplied complaint-time narrative, identify BNS 2023 provisions that are supported, conditional, not supported, or insufficiently established by the text. This is a research annotation task, not a guilt decision, prediction of court outcome, reproduction of police charges, or legal advice to a complainant.

The narratives are judgment-derived complaint-time summaries. Original FIRs were not separately obtained; the narratives are not claimed to be verbatim FIR documents.

## What to do

1. Confirm the packet version, hash, and approved statutory-reference version supplied by the coordinator. Stop if any differs from the approval record.
2. Work only from your blinded narrative/fact packet and the approved pinned BNS text.
3. Record each provision you consider in the independent schema. Verify the section, subsection, and exact title from the approved statute.
4. Quote the exact narrative phrase and identify its sentence/fact location. Explain how it relates to each material statutory ingredient.
5. List missing elements and contrary/limiting facts. State what additional fact would resolve a genuine uncertainty.
6. Set confidence and explain it. Confidence concerns your coding decision, not whether the allegation is true.
7. Complete the overall insufficiency flag and comments. It is acceptable to say that facts are insufficient; do not guess or force a provision.
8. Submit your independent record through the coordinator’s approved secure channel. Keep your file separate and do not share it with the other reviewer before both submissions are locked.

## Classification guide

- **SUPPORTED:** the narrative, if assumed true only for coding, directly supports the material elements under the approved text. It is not proof or a finding of guilt.
- **CONDITIONAL:** support depends on a named unresolved fact or legal condition.
- **NOT_SUPPORTED:** the narrative does not support a material element or affirmatively limits the candidate. This does not mean no offence occurred.
- **INSUFFICIENT_INFORMATION:** the narrative does not provide enough to classify without assumptions.

For a multi-event narrative, consider separate provisions for distinct acts. Do not infer intent, value, relationship, injury severity, or other facts that are not stated. Do not elevate severity based solely on an outcome. Explain possible overlap rather than silently choosing one provision.

## Prohibited source and case searching

Do not search public records, judgments, news, websites, unique narrative phrases, amounts, or other facts to identify a case. Do not look for or use police/court-reported sections. Such searches could reveal source allegations/outcomes and contaminate independent ground-truth work. If you recognize a case or receive outside information, stop and notify the coordinator; do not include identifying details in your submission.

Do not request, open, or use the source mapping, candidate dataset, source manifest, source intake, verification addendum, held/deferred files, AI preliminary annotations, or another reviewer’s work. Police-reported and court-recorded provisions are not automatic ground truth and are not provided for this task.

## Confidentiality and handling

Use the packet only for the approved study. No redistribution, onward sharing, screenshots, public links, public repositories, or ordinary email attachments. Keep local copies only in institution-approved encrypted storage. Follow the approved retention and secure deletion/return instructions. Do not discuss case-specific annotations with the other reviewer before independent submission is locked.

If access is misdirected, a file is lost, the packet hash differs, the approved statute is unavailable, or a privacy/legal concern arises, stop and contact the coordinator. Do not fix or augment the narrative yourself.
