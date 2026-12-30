# BNS Step 2B Issue Register

Audit cutoff: 2026-12-30. No legal text or index was modified.

| ID | Severity | Finding | Evidence | Recommended action |
|---|---|---|---|---|
| BNS-01 | Critical | Local `bns_raw.pdf` cannot be authenticated as an official India Code/Gazette file or assigned an edition. | Local hash exists, but PDF metadata says Word 2021/Lenovo; no remote byte comparison. | Acquire exact official file from the live record, preserve it, record hash/size/pages/time, and document chain of custody. |
| BNS-02 | Critical | No full 358-section official-to-local text reconciliation has been completed. | CSV has 358 rows but official presence/title/text are marked unverified. | Compare every section, nested clause, proviso, exception, illustration and cross-reference against pinned official bytes; legal reviewer resolves differences. |
| BNS-03 | High | The source URL configured in parser (`a202345.pdf`) differs from official PDF search candidate (`a2023-45.pdf`); live record link unresolved. | Direct web file opens redirected; shell fetch DNS failed. | Record actual href/redirect and retrieve exact current linked file. |
| BNS-04 | High | Remote official PDF size, page count, SHA-256 and byte identity are unavailable. | Raw official bytes not retrieved. | Capture properties from the downloaded authoritative file; do not infer them from search snippets. |
| BNS-05 | High | `bns_sections_enriched.json` has no identified writer/author or enrichment provenance. | No active writer found; first Git appearance is an add in `5756ff0`. | Identify source records and enrichment process or label fields unverified and rebuild in a separate review branch only after approval. |
| BNS-06 | High | Parser replay blocked by missing PyMuPDF (`fitz`). | Import failure in active Python environment. | Use a reproducible dependency environment, redirect all outputs to temporary paths, and record exact run. |
| BNS-07 | High | Later amendment status is incomplete through 2026-12-30. | Official 2024/2026 bill introductions found; late-2026 §63/§70 bill leads lack captured official text/status. | Verify all bill lifecycle milestones from official House/Gazette/India Code records. |
| BNS-08 | High | Section 106(2) later commencement status remains unresolved after S.O. 850(E). | Original exception verified; no later notification was conclusively searched across full cutoff. | Search the Gazette and official notification index through cutoff date. |
| BNS-09 | Medium | Parser transformations could affect legal punctuation or provision boundaries. | Heuristic anchors, numeric-line cleanup, chapter-header truncation and penalty extraction are visible in script. | Audit generated text against official page/paragraph locators and retain source-to-output trace. |
| BNS-10 | Low | Research Chroma metadata confirms expected model/dimension/count, but it does not itself prove statutory accuracy. | Read-only DB metadata and prior build report. | Keep technical index provenance separate from legal corpus validation. |

## Counts and current local findings

- Structured corpus: 358 rows; unique section numbers 1–358; no local number gaps or duplicate section numbers.
- Research Chroma: 536 BNS records across 358 section identifiers; previous build record reports all 536 vectors dimension-checked at 768. Production Chroma was not accessed.
- Local parser/enriched base fields: exact equality across six common fields. This is not an independent statutory match.
- No source mapping, AI preliminary annotation, candidate labels or pilot provisions were consulted.

## Disposition

No discrepancies were repaired. Overall status remains **NOT VERIFIED** until BNS-01 through BNS-08 are resolved sufficiently for a qualified legal review.
