# Step 2D — Derived `penalty` Field Audit

## Reproduction and counts

A fresh in-memory parser run used `ai/rag/parser/build_bns_dataset.py` and the existing local raw PDF. It extracted 112 pages / 400,134 characters, parsed 358 sections, and emitted no section-slice notes. It did not write any project file. Comparing each newly derived `penalty` to the stored field in `bns_sections_enriched.json` produced: **0 matches and 0 differences**. Every difference is `STORED_BLANK_DERIVED_NONEMPTY` (302 records): the enriched value is empty while current parser output is non-empty. No stored non-empty value, whitespace-only difference, or differing non-empty pair was observed.

Of the non-empty derived outputs, 240 contain a phrase matching the parser’s narrow punishment-formula signal (`shall be punished`, `shall also be liable`, or `shall be liable to`); 62 contain one of the parser’s broad keywords but lack those phrases. This is a mechanical grouping, not a legal classification. The latter group demonstrates why “derived penalty” cannot be treated as an authoritative penalty field.

The complete 358-row value comparison is `BNS_STEP2D_PENALTY_FIELD_DIFFERENCE_AUDIT.csv`; long values are preserved as parser output and are not restated here as legal findings. Representative section IDs: `bns_2` derives a trailing illustration sentence containing death; `bns_4` derives punishment language from a general punishment provision; `bns_57` derives a formula-shaped punishment clause. These examples show different kinds of text captured by the heuristic, not errors adjudicated against an official source.

## Code and history findings

Current `build_bns_dataset.py` uses `PENALTY_RE`, a sentence regex matching any text containing `imprisonment`, `fine`, `forfeiture`, `death`, or `life imprisonment`, then retains the last one or two matches. This can capture penalty clauses, general punishment rules, and illustration or other context. Historical parser code in commit `a6297d9` contains the same extraction function and selection rule; no parser implementation change explaining the 302 differences was found. Git history provides a direct transition: the parent of commit `5756ff0` has 302 non-empty `penalty` values and 56 empty values; the current parser replay matches all 358 parent values exactly. Commit `5756ff0` changed `bns_sections.json` with 302 deletions and 302 additions, replacing those 302 populated penalty strings with empty strings, and added `bns_sections_enriched.json`, whose corresponding penalty values are also blank. The commit does not identify a script or rationale for clearing them. The transformation to blank is established; whether it was manual curation, a script, or a deliberate omission is unknown.

No official source bytes were available, so local-vs-official source-version differences cannot be tested. The replay used the same local raw PDF; the 302 values match the historical parent output exactly. Thus a parser implementation change and local source-version difference do not explain these 302 mismatches. The immediate cause is the data transformation in commit `5756ff0`; its rationale/process remains unresolved. The extraction itself is demonstrably broad and some historical values are not reliably penalty-only text.

No penalty field was overwritten.
