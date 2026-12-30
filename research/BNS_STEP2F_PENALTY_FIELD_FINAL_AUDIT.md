# Step 2F — `penalty` Field Final Audit

## Reconfirmed counts and history

Fresh in-memory replay of `build_bns_dataset.py` against the existing local BNS PDF produced 358 records. Compared to the stored `bns_sections_enriched.json` field, **56 values matched and 302 differed**. All 302 differences are stored blank vs. fresh non-empty. The replay exactly matched all 358 `penalty` values from the parent of commit `5756ff0`; that commit changed `bns_sections.json` by 302 deletions and 302 additions, replacing the 302 strings with blanks. It added `bns_sections_enriched.json` with those fields blank. The clearing rationale and exact process/script are not recorded. No values were restored.

## Exact transformation and limits

In `ai/rag/parser/build_bns_dataset.py`, `PENALTY_RE` matches any sentence containing one of `imprisonment`, `fine`, `forfeiture`, `death`, or `life imprisonment`; `extract_penalty()` returns only the last one or two matches. This is a heuristic substring selector, not an extraction of a formally identified punishment clause. Of the 302 replay strings, 240 contain a punishment-formula phrase (`shall be punished`, `shall also be liable`, or `shall be liable to`) and 62 contain a matched keyword but none of those formula phrases. In 36 of the 302, the section has more than two regex matches, so earlier matches are discarded.

Clear false-positive/context examples include section 2 and section 3, where trailing illustrations discuss death, and section 4, which lists general classes of punishment rather than an offence-specific punishment. Section 8’s tail captures illustrative payment language. Some formula-bearing outputs may still be incomplete: section 308 has seven regex matches but only the last two survive, dropping earlier clause punishments. These counts establish parser behavior, not legal findings. No matching penalty values were checked against a legally approved source beyond the local section body.

The parser code is the same in the historical commit and current working tree. The difference is the corpus-field blanking at commit `5756ff0`, not a parser implementation change. The local text fields compare to the 2025 India Code text, but exact legal meaning of every heuristic string is not validated. The `penalty` field does **not** enter document construction or retrieval inputs.
