# Evaluation artifacts

Run outputs are JSON files written by `run_research_experiment.py`. They include the immutable config snapshot, hashes, commit, case-level ranks, backend diagnostics, and latency. Raw complaint text is never copied to artifacts. Keep `experiment_tracker.csv` and `experiment_tracker.json` append-only summaries; do not check secrets or raw complaints into version control.
