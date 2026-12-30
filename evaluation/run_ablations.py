import argparse
from pathlib import Path

from evaluation.evaluate_metrics import run_metrics_evaluation
from evaluation.run_evaluation import PROJECT_ROOT, run_benchmark


RETRIEVAL_MODES = ("hybrid", "dense", "lexical", "exact")


def run_ablation_suite(generation_mode: str = "offline") -> None:
    output_root = PROJECT_ROOT / "evaluation" / "ablations"
    for retrieval_mode in RETRIEVAL_MODES:
        for use_rrf in (False, True):
            suffix = "rrf" if use_rrf else "first_rank"
            ablation_dir = output_root / f"{retrieval_mode}_{suffix}_{generation_mode}"
            predictions_path = ablation_dir / "predictions.json"
            run_benchmark(
                mode=generation_mode,
                retrieval_mode=retrieval_mode,
                use_rrf=use_rrf,
                output_path=predictions_path,
            )
            run_metrics_evaluation(predictions_path, ablation_dir)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run retrieval ablations. Offline and live outputs use separate directories.")
    parser.add_argument("--generation-mode", choices=("offline", "live", "retrieval_fallback"), default="offline")
    run_ablation_suite(parser.parse_args().generation_mode)
