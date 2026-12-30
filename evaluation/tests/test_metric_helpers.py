from evaluation.evaluate_metrics import percentile
import csv
import json

from evaluation.evaluate_metrics import run_metrics_evaluation


def test_percentile_uses_nearest_rank():
    assert percentile([1.0, 2.0, 3.0, 4.0], 50) == 2.0
    assert percentile([1.0, 2.0, 3.0, 4.0], 95) == 4.0


def test_percentile_empty_input_is_zero():
    assert percentile([], 95) == 0.0


def test_unavailable_retrieval_backend_is_reported_as_na(tmp_path):
    predictions = [{
        "id": "X1", "category": "theft", "incident": "A test incident.",
        "expected_supported": ["303"], "expected_uncertain": [],
        "predicted_supported": [], "predicted_uncertain": [],
        "ranked_retrieval_sections": [], "retrieval_metrics_status": "unavailable",
        "retrieval_backend_status": "unavailable", "evaluation_mode": "offline_deterministic_baseline",
        "provider_trace": [],
    }]
    source = tmp_path / "predictions.json"
    source.write_text(json.dumps(predictions), encoding="utf-8")
    report_dir = tmp_path / "report"
    run_metrics_evaluation(source, report_dir)
    with (report_dir / "evaluation_results.csv").open(encoding="utf-8", newline="") as handle:
        row = next(csv.DictReader(handle))
    assert row["Retrieval_Recall_At_5"] == "N/A"
    assert "Not available" in (report_dir / "evaluation_report.md").read_text(encoding="utf-8")
