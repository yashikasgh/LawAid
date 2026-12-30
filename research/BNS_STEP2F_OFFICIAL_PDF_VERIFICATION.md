# Step 2F — Official PDF Verification

Audit date: 2026-12-30 UTC.

## India Code consolidated PDF

- Path: `C:\Users\rajse\Desktop\LawAid\research\sources\official\india_code_bns_as_on_2025-10-06.pdf`
- Size: 1,115,210 bytes
- SHA-256: `d4449e9995b21fd52627811d08f9d21feda6a3678b7e5355b651242d152167f5`
- Pages: 112
- Document text on page 1: “The Bharatiya Nyaya Sanhita, 2023”, “ACT NO. 45 OF 2023”, “[As on the 6th October, 2025]”.
- PDF metadata: title blank; author `Lenovo`; creator/producer Microsoft Word 2021; creation/modification `D:20251107124518+05'30'`; unencrypted. Metadata does not authenticate publisher; the document’s face and owner-provided [India Code endpoint](https://indiacode.gov.in/server/api/core/bitstreams/8007a80e-259b-429d-9ca4-1a2f474b5000/content) identify the intended source.
- Filename and visible edition label agree. Local filesystem modification timestamp is recorded in the manifest but is not treated as a verified acquisition date.

## Original Gazette PDF

- Path: `C:\Users\rajse\Desktop\LawAid\research\sources\official\bns_act_45_of_2023_original_gazette.pdf`
- Size: 1,382,923 bytes
- SHA-256: `67c92f7869420685e6cdc29b1bdde19fff91312b10241b3ed3e1163c5399600b`
- Pages: 102
- Page 1 visibly identifies *The Bharatiya Nyaya Sanhita, 2023*, No. 45 of 2023, assent/publication date 25 December 2023; Gazette Part II, Section 1, No. 53.
- PDF metadata: title/author/creator blank; producer iTextSharp 5.5.13.1; creation 25 Dec 2023 21:08:46 IST and modification 21:11:37 IST; unencrypted.
- Filename and visible Act identity agree. The official [e-Gazette record](https://egazette.gov.in/WriteReadData/2023/250883.pdf) is the source URL supplied in repository provenance. Local filesystem timestamp is not treated as acquisition date.

## Reconciliation result

The India Code PDF was read locally and page text was extracted. The row-level reconciliation classifies 356 sections as `FORMATTING_ONLY_DIFFERENCE`, section 358 as `EXTRA_LOCAL_TEXT`, and section 146 as `UNRESOLVED` because automated normalized full-text comparison did not establish equality. Section 358’s statutory body matches, but its local text field includes the following Statement of Objects and Reasons. The extraction reports matching title and chapter assignments for all 358 rows. Therefore 357 statutory bodies matched after the stated normalization and one remains unresolved; the blanket all-358 claim is not supported. See `BNS_STEP2F_COMPLETE_SECTION_RECONCILIATION.csv` for per-section details.

The original Gazette has marginal headings in a separate narrow column. Visual inspection of its first page confirms that layout; extracted text interleaves or relocates those headings. A full page-by-page visual comparison was not performed. Its 358 section-level results therefore remain `UNRESOLVED`; this is not counted as 358 verified Gazette matches.

The result establishes a local text match to the identified October 2025 India Code copy under the stated extraction normalization. It does not establish legal currency as of 30 December 2026, nor resolve all amendment/commencement status.
