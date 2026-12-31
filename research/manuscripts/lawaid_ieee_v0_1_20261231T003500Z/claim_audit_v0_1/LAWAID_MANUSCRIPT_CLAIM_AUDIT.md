# LawAid manuscript v0.1 claim audit

## Scope and outcome

The DOCX and Markdown were inspected without editing either. The evidence matrix
contains claim-level records and individual numeric cells for Tables I–III.
The DOCX contains the same nonempty prose paragraphs and all three table
headers and rows as the Markdown after removing Markdown bold markers.

The draft is suitable as an exploratory description with the qualifications
listed in the corrections register. It is not evidence of legal accuracy,
anonymity, a validated benchmark or an optimal scoring weight. The official
benchmark remains BLOCKED and external annotation remains HOLD.

## Evidence method

The four dossier files were read alongside saved 4C, 4F, 4H, 4I and 4J artifacts,
the current implementation and the manuscript reference-verification record.
The matrix distinguishes implementation behavior from recorded execution and
human approval. Current source lines do not establish the exact historical
source revision. Manifest values and recorded hashes do not independently
prove that historical execution took place.

The 55 displayed numerical cells were checked against the dossier CSV and
their underlying saved CSVs. For Tables I and III, per-case values were
averaged. Table II was checked against the saved aggregate stability table.
Values were rounded to three decimals using decimal half-up rounding.
All 55 matched. The eight-case mean is descriptive.

Saved ranking records were also compared by case, section, rank and score.
4I D matched 4H, and 4J weights 0 and 0.1 matched 4I C and 4H respectively.
The 4F final list contained 158 floor-distance rows, 115 keyword-only and
43 mixed. The 4H final list contained 120 dense-only and 40 mixed rows.
The 4H validation file contained 505 passing rows, including 171 keyword-only
case-section pairs in the candidate union. Canonical-title candidates were zero.
All listed output hashes in the five run manifests matched the local files
checked. No retrieval or model call was performed.

## Material qualifications

- The draft should explicitly include the similarity bonus in the E3
  description. The current E3 section reranker applies it.
- “Dense-only bonus” can be read as excluding mixed-source sections. The rule
  actually uses a measured dense distance for both dense-only and mixed sections.
- The exploratory corpus is enriched and unapproved. The provisional
  339-record statutory-only candidate is separate and is not used here.
- Legal fidelity, privacy and institutional approvals remain human decisions.
  The source and timing records establish neither privacy guarantees nor
  legal correctness. The original FIRs were not separately obtained.
- Latencies have different scopes. 4H includes checks and workflow, 4I is
  in-memory selection or scoring, and 4C E1 is reused historical timing.
  No controlled repeated timing or deployment throughput study is available.

## Reference checks

[1] The [Emerald record](https://www.emerald.com/ftinr/article-abstract/4/1-2/1/1326508/The-Probabilistic-Relevance-Framework-BM25-and?redirectedFrom=fulltext)
supports the title, authors, DOI and 2009 publication date. It also displays
2010 copyright. [2] The [ACL record](https://aclanthology.org/2020.emnlp-main.550/)
supports the title, authors, pages and DOI. [3] The
[SIGIR program](https://www.sigir.org/sigir2009/Program/posters.html) and
[author-hosted paper](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf)
support title, authors and conference. The draft supplies no DOI or pages for
[3]. [4] The [Nomic report](https://static.nomic.ai/reports/2024_Nomic_Embed_Text_Technical_Report.pdf)
supports title, authors and report identity. The 2024 preprint date is
corroborated by [the preprint record](https://arxiv.org/abs/2402.01613).
A later journal version exists and should not be conflated with the report.

## Files and boundaries

The CSV uses only VERIFIED, PARTIALLY VERIFIED, UNSUPPORTED and
PENDING HUMAN APPROVAL. VERIFIED means supported within the stated scope.
It does not imply independent legal review. The corrections file proposes
changes only. No manuscript, gate or historical result was edited.

Draft SHA-256 at audit

- DOCX `c08b2e268be4b381f1499031f4a7f0790b2952be9a24a7e6a3b3ee86c95575f9`
- Markdown `c0ef0686080652d9274fea766e97a37216fd398fb8a0dc2465225ca748072271`
