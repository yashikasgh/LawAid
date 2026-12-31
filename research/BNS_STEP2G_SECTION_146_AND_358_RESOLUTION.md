# Step 2G — Sections 146 and 358

Audit date: 30 December 2026 UTC. This is a source comparison, not a legal opinion.

## Section 146 — resolved against the two available PDFs

- Local record: section 146, title `Unlawful compulsory labour.` The `bns_sections.json` and `bns_sections_enriched.json` section title, chapter, and text are equal.
- Original Gazette: PDF page 47 (printed page 47). The body reads: “Whoever unlawfully compels any person to labour against the will of that person, shall be punished with imprisonment of either description for a term which may extend to one year, or with fine, or with both.” The marginal heading reads “Unlawful compulsory labour.”
- India Code consolidated copy: PDF page 59. The rendered page visibly shows the same title and body, followed by the Chapter VII heading.
- Parser replay: the project parser was re-executed in memory against the existing local raw PDF. It reproduced the stored section 146 fields exactly. This replay confirms reproducibility of local parser output; the two rendered official-source pages provide the source comparison.
- Finding: the Step 2F automated source comparison did not isolate the following Chapter VII heading from the Gazette page's section body. Once that chapter heading is treated as a separate boundary, the statutory body and title match on the inspected source pages. No local record was edited.
- Reconciliation class and severity: the prior `UNRESOLVED` automated row is resolved to a formatting/extraction-boundary difference. Severity is low for statutory meaning; no body-text difference was observed on the two rendered source pages.

## Section 358 — resolved boundary; extra material is not part of the section

- Local record: section 358, title `Repeal and savings.` It includes subsections (1)–(4), followed by the words `STATEMENT OF OBJECTS AND REASONS` and that separate material.
- Original Gazette: PDF page 102 (printed page 102). The visually inspected page shows section 358 through subsection (4), then a rule and the signature block. The parent-Act locator `45 of 1860.` is printed in the right margin, separate from the body.
- India Code consolidated copy: PDF pages 110–111 show section 358, including subsection (4). PDF page 112 begins the separate `STATEMENT OF OBJECTS AND REASONS`.
- Finding: subsection (4) is part of section 358. The trailing Statement of Objects and Reasons is editorial material after the statutory section, not part of section 358. The parent-Act locator is marginal material in the Gazette, although the India Code PDF places it parenthetically in the text flow.
- Reconciliation class and severity: `EXTRA_LOCAL_TEXT` after the statutory boundary. Severity is material for retrieval/index construction because the extra editorial text could be indexed as section 358; it is not evidence of a difference in the provision's body. No local record was edited.
- Parser replay: the parser replay reproduces the existing local text, including the trailing statement. That is an extraction boundary issue, not evidence that the statement is statutory text.
- Candidate handling: the new research candidate stops at the end of subsection (4), separates the parent-Act locator into a note, and leaves both original JSON corpora unchanged.

## Parser replay result

Using `ai/venv/Scripts/python.exe`, `build_bns_dataset.py` extraction, TOC parsing, section slicing, and dataset construction ran in memory. It returned 358 sections with zero anchor review notes. The replay matched every stored `section_id`, `number`, `title`, `chapter`, and `text` field in both local JSON files. It differed on 302 `penalty` values, as recorded in Step 2F; none were restored. No output-writing or validation function that writes the review log was called.

## Limits

The Step 2G Gazette scan found all 358 section anchors and compared body text. It is not a 102-page manual legal review. Only Gazette pages 1 (identity, prior review), 47, 51, 84, and 102 were individually rendered and inspected for this closeout. The remaining Gazette pages were not individually visually reviewed. Nineteen automated body comparisons remain unresolved and are excluded from the candidate. The 2025 India Code copy does not establish the law in force on 30 December 2026.
