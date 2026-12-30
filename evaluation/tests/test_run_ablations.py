from pathlib import Path

from evaluation import run_ablations


def test_ablation_grid_contains_four_retrievers_and_both_rrf_states(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(run_ablations, "PROJECT_ROOT", tmp_path)
    def fake_benchmark(**kwargs):
        calls.append((kwargs["retrieval_mode"], kwargs["use_rrf"], kwargs["mode"], kwargs["output_path"]))
        kwargs["output_path"].parent.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(run_ablations, "run_benchmark", fake_benchmark)
    monkeypatch.setattr(run_ablations, "run_metrics_evaluation", lambda *args: None)
    run_ablations.run_ablation_suite("offline")
    assert len(calls) == 8
    assert {(mode, rrf) for mode, rrf, _, _ in calls} == {
        ("hybrid", False), ("hybrid", True), ("dense", False), ("dense", True),
        ("lexical", False), ("lexical", True), ("exact", False), ("exact", True),
    }
    assert all(mode == "offline" for _, _, mode, _ in calls)
    assert all(Path(tmp_path, "evaluation", "ablations", f"{retrieval}_{'rrf' if rrf else 'first_rank'}_offline").exists()
               for retrieval, rrf, _, _ in calls)
