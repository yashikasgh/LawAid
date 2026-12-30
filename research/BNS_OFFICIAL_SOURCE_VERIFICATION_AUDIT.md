# BNS Official Source Verification Audit — Step 2B

Audit date: 2026-12-30 (UTC). Status: **NOT VERIFIED**.

## Official source identity

The official India Code record identifies **The Bharatiya Nyaya Sanhita, 2023**, Act ID 2023-45, Act No. 45 of 2023, assent/enactment date 25 December 2023, Ministry of Home Affairs, Department of Internal Security, enforcement date 1 July 2024. The [original Gazette publication](https://egazette.gov.in/WriteReadData/2023/250883.pdf) is Gazette of India Extraordinary, Part II, Section 1, No. 53, dated 25 December 2023; it states Presidential assent on that date. The [India Code Act record](https://www.indiacode.nic.in/indiacode/handle/123456789/20062?col=123456789%2F1362&view_type=search) and the [India Code English PDF candidate](https://www.indiacode.nic.in/bitstream/123456789/20062/1/a2023-45.pdf) were inspected through official-site/search text.

The PDF search text identifies the consolidated text as “As on the 6th October, 2025.” The official raw file was not fetched into the workspace. Direct opens of both `a2023-45.pdf` and the project-configured `a202345.pdf` redirected through the available web fetcher to `indiacode.gov.in`; shell HTTP requests failed with DNS resolution errors. Therefore the exact file currently linked by the live record, redirects, bytes, page count, file size, and SHA-256 remain **UNKNOWN**. The web search index exposed parsed contents for the hyphenated URL, but that is not byte-level access and does not establish that the local PDF is identical.

The Government of India Gazette and India Code are primary official sources. The local raw file’s PDF metadata (Microsoft Word 2021/Lenovo) is not treated as proof of authenticity.

## Enactment and commencement

The [original Gazette](https://egazette.gov.in/WriteReadData/2023/250883.pdf) verifies assent 25 December 2023. Home Affairs notification **S.O. 850(E)** dated 23 February 2024 appoints 1 July 2024 as commencement except BNS section 106(2); see the [Gazette notification issue](https://egazette.gov.in/WriteReadData/2024/252353.pdf). The exception in this notification is verified. A later commencement instrument for section 106(2) was not established from the evidence captured here, so its status after the initial exception remains unresolved in this audit.

## Amendment chronology and operative status

Official bill documents establish introduction, not enactment. No assent, enacted amendment Act, or commencement notification for the following proposals was verified in the examined primary records:

| Date | Proposal | Provisions proposed | Evidence/status |
|---|---|---|---|
| 26 Jul 2024 | BNS (Amendment) Bill, 2024, Bill XXVII of 2024 | §63 Exception 2; §83; proposed §110A | [Rajya Sabha as-introduced bill](https://sansad.in/getFile/BillsTexts/RSBillTexts/Asintroduced/7-BNS_AD%20SIngh-E731202482858PM.pdf?source=legislation). Later status not conclusively established. Not treated as operative. |
| 7 Feb 2025 | BNS (Amendment) Bill, 2024, Bill XXXIX of 2024 | §63 Exception 2 | [Rajya Sabha as-introduced bill](https://sansad.in/getFile/BillsTexts/RSBillTexts/Asintroduced/9e214202544058PM.pdf?source=legislation). Later status not conclusively established. Not treated as operative. |
| 6 Feb 2026 | BNS (Amendment) Bill, 2024, Bill LXXVIII of 2024 | §§103, 196, 298, 299 | [Official Gazette publication of bills introduced in Rajya Sabha](https://egazette.gov.in/WriteReadData/2026/269916.pdf). No enactment evidence captured. |
| 13 Mar 2026 | BNS (Amendment) Bill, 2026, Bill I of 2026 | proposed §24A | [Official Gazette publication](https://egazette.gov.in/WriteReadData/2026/270936.pdf) and [Rajya Sabha debate record](https://cms.rajyasabha.nic.in/UploadedFiles/Debates/OfficialDebatesDatewise/Floor/270/1332026/13032026.pdf), both identify it as introduced. No enactment/commencement evidence captured. |
| Reported 24 Dec 2026 | BNS (Amendment) Bill, 2026 (section 63 etc.) | §63 and other provisions | Secondary bill trackers surfaced this lead. Official bill text/status not captured. **UNRESOLVED**; not treated as operative. |
| Reported 24 Dec 2026 | BNS (Amendment) Bill, 2025 (new §§70A, 70B etc.) | §§70A, 70B and other provisions | Secondary bill tracker surfaced this lead. Official bill text/status not captured. **UNRESOLVED**; not treated as operative. |

The 2026 §63/§70 leads are included because they appeared in discovery results close to the cutoff; they are not primary-source verification. No amendment is incorporated into the local corpus by this audit. As a result, the statement “no operative change affects the local corpus” cannot be made safely.

## Baseline recommendation

For a reproducible benchmark, the target should be one pinned official English edition, preferably the original enacted text plus separately recorded commencement status, or a verified consolidated edition with a date. Keep the original enacted text, a publisher’s consolidated text, and the text legally in force on a cutoff date as distinct version concepts. The local corpus cannot yet be assigned to either the 2023 enacted text or the 6 October 2025 consolidated text with evidence. Do not use it as an approved statutory gold reference until source identity and a complete section-level reconciliation are completed by a qualified legal reviewer.

## Local corpus / pilot boundary

`bns_sections_enriched.json` has 358 rows, section numbers 1–358, no duplicate section numbers, no missing numbers in that range, and no empty `text`, `title`, `chapter`, or `section_id` fields. Its six parser fields exactly match `bns_sections.json`; that is a local consistency result only. The one repeated title string is the same generic heading for sections 39 and 42 and is not, by itself, a duplicate section.

No pilot case sections or labels were inferred. Restricted mappings and the AI preliminary annotation artifact were not accessed. The annotation readiness file remains on HOLD for statutory reference approval.

## Decision

**NOT VERIFIED.** The official Act identity, assent, and original commencement instrument are established. However, the local raw source/edition is not authenticated, remote PDF technical properties are unavailable, the exact India Code link spelling is unresolved, all-section legal text has not been compared with a pinned official source, parser replay is blocked by missing PyMuPDF, and late-2026 proposal status is incomplete. Technical local consistency does not equal legal approval.
