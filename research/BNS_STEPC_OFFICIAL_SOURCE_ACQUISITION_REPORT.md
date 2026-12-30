# Step 2C — Official Source Acquisition Report

Audit date: 2026-12-30 UTC. Scope: resolve acquisition of authoritative BNS text editions and record what was actually obtained.

## Result

**No official PDF bytes were acquired in this run.** Shell HTTP HEAD attempts to the official Gazette original and India Code candidate URLs failed with `No such host is known` (DNS resolution failure). The available web text fetcher redirected direct PDF opens to `https://indiacode.gov.in/`; parsed search text is not a downloaded file and supplies no byte-level evidence. No local PDF was written, no final response headers or redirect chain were captured, and no remote size, page count, or SHA-256 can be reported.

| Source | Candidate URL | Acquisition status |
|---|---|---|
| Original Gazette, Gazette of India Extraordinary Part II Section 1 No. 53, 25 Dec 2023 | [egazette.gov.in PDF](https://egazette.gov.in/WriteReadData/2023/250883.pdf) | DNS failure; no bytes |
| Consolidated India Code edition labeled “As on 6 October 2025” in indexed source text | [India Code PDF](https://www.indiacode.nic.in/bitstream/123456789/20062/1/a2023-45.pdf) | DNS failure; no bytes; exact live record attachment not established |
| Alternate project-configured India Code URL | [India Code PDF](https://www.indiacode.nic.in/bitstream/123456789/20062/1/a202345.pdf) | DNS failure; no bytes |
| Official Act record | [India Code Act record](https://www.indiacode.nic.in/indiacode/handle/123456789/20062?col=123456789%2F1362&view_type=search) | Official record metadata observed via web text; not a PDF acquisition |

The India Code record identifies Act 45 of 2023, assent 25 December 2023. The original Gazette and S.O. 850(E) links are known, but neither PDF was acquired here. Commencement evidence previously inspected identifies 1 July 2024 as the effective date except BNS §106(2); later commencement of §106(2) remains unresolved.

## Manual acquisition checklist

1. Open the India Code Act record from an environment with working network access and follow its own “View”/download link. Save the resulting PDF without renaming or editing into a new restricted, versioned source directory. Separately acquire the original Gazette PDF from the official e-Gazette record.
2. Record retrieval timestamp (UTC), exact clicked record, final URL, HTTP status, content type, byte count, page count, and SHA-256 for each file. Preserve the original files read-only and record who acquired them.
3. Confirm the consolidated edition label from the PDF itself. Do not infer that label from a search snippet. Compare the consolidated copy with the original Gazette plus only officially verified amendments.
4. After acquisition, independently verify all 358 section numbers, headings, full text, exceptions, provisos, explanations, illustrations, punctuation, and cross-references. Log each mismatch; never auto-correct the corpus.
5. Only after legal review approve a dated baseline and create any corrected corpus as a separate version.

## Blocking decision

Official text reconciliation is stopped. See `BNS_STEPC_SECTION_RECONCILIATION.csv`: its 358 rows are a worklist, not comparison findings. No legal-text accuracy claim follows from local-to-local agreement or parser replay.
