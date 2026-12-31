# Step 4F corrected E4

The historical Step 4C E4 is classified as `E4_PREVIOUS_RUN_DENSE_ONLY_NOT_VALID_HYBRID`. Its files and manifest remain unchanged. See [the contribution audit](STEP4E_RETRIEVAL_CONTRIBUTION_AUDIT.md).

The new research runner calls the existing strict dense retrieval, canonical offence-title metadata lookup and keyword search independently. The keyword channel runs even when dense retrieval fills its requested depth. A title lookup requires a matching term from the existing extractor. Zero matches are recorded. Channel failures stop the run.

Each channel receives a depth of 60. Each document list has ranks starting at 1. Channel names serve as query keys for the existing `rerank_section_candidates` implementation. It retains the best document rank per section and channel. The repository formula uses reciprocal ranks with k=60 and diminishing weights 1, 0.5, 0.25 and 0.125. The output also records the unweighted reciprocal-rank sum for comparison. The configured bonus is 0.1 times `max(0, 1 - best_distance/2)`. The final score is the weighted sum plus the bonus, rounded to six decimals.

The existing title and keyword helpers supply heuristic distances. Applying the repository's similarity transform to these values does not establish calibrated similarity across channels. This is an exploratory use of the existing formula. Source membership and channel ranks are recorded for each section. A section can occur in multiple channels.

Run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\evaluation\experiments\lawaid_e1_e4\run_step4f_corrected_e4_local.ps1` from the project root on the machine running Ollama. The launcher verifies the model digest and embedding dimension. The runner checks the isolated snapshot and packet hashes and writes a new `step4f_corrected_e4_<timestamp>` directory under `evaluation/results/lawaid_e1_e4_exploratory/`.

The runner records channel counts, document candidates, section rankings, score components, latency, comparison with saved E2 and output hashes. It performs no benchmark accuracy calculation. The official benchmark remains BLOCKED. Live results require the local run.
