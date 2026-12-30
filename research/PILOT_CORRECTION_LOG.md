# Pilot correction log — Step 3E

Date: 2026-12-30 UTC. No legal labels were assigned, no adjudication was performed, and no train/test split was created.

## Packet/data corrections

| Case | Change applied | Rationale |
|---|---|---|
| PILOT-002 | Both packet and candidate narratives/facts now state ₹11 lakh. | User-directed decision: retain because it may be material to the alleged transaction; subject to privacy review. No account, contact, or unrelated financial identifiers were introduced. |
| PILOT-003 | Removed CCTV availability and hospital/judicial observations from the complaint narrative and packet facts. Added them to restricted source-context fields with an explicit note that complainant-time knowledge is not established. | The original FIR was not obtained; do not present later evidence or judicial observations as complainant-known facts. |
| PILOT-004 | Removed later medical-record collection and cross-FIR reference from packet narrative/facts. Preserved both in separate restricted source-context fields. Kept the alleged door/lock action, hammer assault, later shop assault, threats, family relationships and participant sequence. | Preserve incident sequence while distinguishing later medical/procedural context and retaining cross-FIR information internally. |
| PILOT-006 | Limited the packet to the discovery-time tampered shutter and missing ₹10 lakh. Moved police/crime-team activity, fingerprints, seized iron rod, later CCTV and recoveries to a restricted post-report timeline. | Avoid presenting investigation activity as original complaint facts; retain the amount and discovery facts. |
| PILOT-008 | Limited the packet to the online complaint reporting an allegedly unauthorized ₹95 lakh transfer by unknown persons. Moved phone compromise, contact alteration/impersonation and subsequent fund movement to restricted investigation context. | The original complaint was not obtained; later investigative mechanism must not be shown as complaint-time information. |

Both reviewer packets were regenerated from the same corrected records. All annotation fields remain null. The candidate dataset was synchronized to the same narratives/facts; gold labels remain empty and splits unassigned.

## Backup and promotion sequence

Before changing either packet, protected backups were created:

- `evaluation/datasets/pilot_annotation/backups/20261230T144430Z_annotator_1.jsonl.bak`
- `evaluation/datasets/pilot_annotation/backups/20261230T144430Z_annotator_2.jsonl.bak`

The existing candidate file and restricted source mapping were also backed up as:

- `evaluation/datasets/pilot_annotation/backups/20261230T145000Z_candidate_cases.jsonl.bak`
- `evaluation/datasets/pilot_annotation/backups/20261230T145000Z_internal_source_mapping.json.bak`

Corrected packets, candidate file and mapping were written under the ignored `staging_20261230` directory. Stage checks verified packet count, exact ID alignment, narrative/fact parity, blank labels, no section-token/source-metadata leakage, no later-investigation details in the five corrected narratives, and candidate schema validation. Only after those checks passed were the staged files copied over the originals. The four backup files and staging directory remain git-ignored and ACL-protected.

## AI preliminary artifact security remediation

Artifact: `evaluation/datasets/ai_preliminary_review/lawaid_ai_preliminary_annotation_8case_pilot.jsonl`.

- Before remediation it was staged as a new Git-index entry (`A`), not present in a local commit. It had no matching local history entry.
- It was removed from the Git index with `git rm --cached`; the local file remains present and unchanged.
- `.gitignore` now excludes both `evaluation/datasets/ai_preliminary_review/` and the exact file path.
- Before remediation its inherited ACL included `S-1-5-21-710308276-4237425640-418761961-2593396871` with Modify. `whoami /user` identified the current account SID as `S-1-5-21-2243513408-3825912503-929086028-1001`. Local account enumeration found no matching local account for the inherited SID; it also had no matching local profile and SID-to-account translation failed. We identified it as an unresolved SID from a different account domain and removed that exact ACE explicitly.
- Final ACL on the containing directory grants Full Control (inheritable to children) only to `DESKTOP-4DSDDBO\rajse`, `NT AUTHORITY\SYSTEM`, and `BUILTIN\Administrators`. Final file ACL grants Full Control only to those same three principals.
- Read-only GitHub API inspection found zero commits for the exact path and no file on the six advertised branches (`dev`, `feature/bns-parser`, `main`, `person3/setup`, `resolve-final-frontend`, `yashika/my-feature`). No prior push to the configured remote was found. This does not rule out forks, deleted refs, caches, or other copies. No history rewrite was performed.
- The file remains a separate AI research artifact and must not be given to annotators. Its proposed sections are not gold labels.

## Files changed

- Replaced `evaluation/datasets/pilot_annotation/annotator_1.jsonl` and `annotator_2.jsonl` only after staged validation.
- Updated `evaluation/datasets/candidate_cases.jsonl` to match corrected packet narratives/facts.
- Updated `evaluation/datasets/pilot_annotation/internal_source_mapping.json` with complaint/investigation context separation and the ₹11 lakh decision.
- Updated `.gitignore` for the AI artifact path/directory and packet backups/staging.
- Removed the AI artifact from the Git index without deleting its local copy; restricted its directory/file ACLs.
- Updated `research/PILOT_ANNOTATION_READINESS.md`, `PILOT_PRIVACY_AUDIT.md`, and `PILOT_NARRATIVE_FIDELITY_AUDIT.md`.
- Updated `evaluation/tests/test_blinded_pilot_packets.py` for post-correction checks.
- Added this correction log.

No commit or push was made. Production retrieval and both ChromaDB collections were untouched.

## Final verification snapshot

- Corrected `annotator_1.jsonl` SHA-256: `45a045f17957d8fe55da43a3ae155ab82d3f7caf82155350bb6424467940bf7`.
- Corrected `annotator_2.jsonl` SHA-256: `45a045f17957d8fe55da43a3ae155ab82d3f7caf82155350bb6424467940bf7` (identical packet contents).
- AI preliminary artifact SHA-256: `f4b65894713589fdd78b4edb0af14f74141b9a1b551d02d9c82115f449550888` (unchanged).
- Test results: pilot packet tests 7 passed; all evaluation tests 66 passed; AI security tests 18 passed; retrieval tests 60 passed plus 8 subtests; `compileall evaluation` passed; candidate dataset validator returned `valid`, 8 records, 0 errors.
- Final AI artifact ACL: `DESKTOP-4DSDDBO\rajse`, `NT AUTHORITY\SYSTEM`, and `BUILTIN\Administrators` only, each with Full Control. The containing directory has the same three principals with inheritable Full Control.
