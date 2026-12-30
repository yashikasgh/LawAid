# LawAid research infrastructure

Start with `IMPLEMENTATION_AUDIT.md`, then follow `EXPERIMENT_PLAN.md`. Research configs live in `../evaluation/configs`; the empty schema-governed workspace lives in `../evaluation/datasets`. Existing application defaults and the 30-case pilot are preserved. Retrieval runs are generation-disabled by default; no external provider calls are needed.

Commands and their actual runtime requirements are documented in the experiment plan. Do not describe an experiment as dense unless the run artifact reports an active vector backend, or BM25 unless the dedicated research baseline is selected.
