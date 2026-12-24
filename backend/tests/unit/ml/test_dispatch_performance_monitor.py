import json

import pandas as pd
import pytest
from app.ml.monitoring.dispatch_performance_monitor import (
    DispatchPerformanceMonitor,
)


def create_artifacts(tmp_path):
    predictions = pd.DataFrame({
        "actual_dispatch_late": [0, 0, 0, 1, 1, 1],
        "predicted_dispatch_late": [0, 0, 1, 0, 1, 1],
        "late_probability": [0.10, 0.20, 0.70, 0.30, 0.80, 0.90],
        "classification_threshold": [0.55] * 6,
    })

    predictions.to_csv(
        tmp_path / "dispatch_test_predictions.csv",
        index=False,
    )

    metadata = {
        "model_name": "Random Forest",
        "evaluation_source": "Reproduced untouched chronological test set",
        "test_samples": 6,
    }

    with (tmp_path / "dispatch_monitoring_metadata.json").open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(metadata, file)


def test_evaluate_returns_dispatch_performance_metrics(tmp_path):
    create_artifacts(tmp_path)

    result = DispatchPerformanceMonitor(
        artifact_dir=tmp_path
    ).evaluate()

    assert result["model_name"] == "Random Forest"
    assert result["observations"] == 6
    assert result["classification_threshold"] == 0.55

    assert result["accuracy"] == pytest.approx(0.6667, abs=0.0001)
    assert result["precision"] == pytest.approx(0.6667, abs=0.0001)
    assert result["recall"] == pytest.approx(0.6667, abs=0.0001)
    assert result["f1_score"] == pytest.approx(0.6667, abs=0.0001)

    assert result["true_negatives"] == 2
    assert result["false_positives"] == 1
    assert result["false_negatives"] == 1
    assert result["true_positives"] == 2


def test_evaluate_reports_actual_and_predicted_late_rates(tmp_path):
    create_artifacts(tmp_path)

    result = DispatchPerformanceMonitor(
        artifact_dir=tmp_path
    ).evaluate()

    assert result["actual_late_rate_pct"] == 50.0
    assert result["predicted_late_rate_pct"] == pytest.approx(50.0)


def test_evaluate_marks_results_as_historical_baseline(tmp_path):
    create_artifacts(tmp_path)

    result = DispatchPerformanceMonitor(
        artifact_dir=tmp_path
    ).evaluate()

    assert result["status"] == "baseline_recorded"
    assert "not live" in result["note"]


def test_missing_prediction_file_raises_error(tmp_path):
    with (tmp_path / "dispatch_monitoring_metadata.json").open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump({"test_samples": 2}, file)

    with pytest.raises(FileNotFoundError):
        DispatchPerformanceMonitor(
            artifact_dir=tmp_path
        ).evaluate()


def test_missing_metadata_file_raises_error(tmp_path):
    pd.DataFrame({
        "actual_dispatch_late": [0, 1],
        "predicted_dispatch_late": [0, 1],
        "late_probability": [0.1, 0.9],
        "classification_threshold": [0.55, 0.55],
    }).to_csv(
        tmp_path / "dispatch_test_predictions.csv",
        index=False,
    )

    with pytest.raises(FileNotFoundError):
        DispatchPerformanceMonitor(
            artifact_dir=tmp_path
        ).evaluate()


def test_missing_required_columns_raises_error(tmp_path):
    create_artifacts(tmp_path)

    pd.DataFrame({
        "actual_dispatch_late": [0, 1],
    }).to_csv(
        tmp_path / "dispatch_test_predictions.csv",
        index=False,
    )

    with pytest.raises(ValueError, match="missing required columns"):
        DispatchPerformanceMonitor(
            artifact_dir=tmp_path
        ).evaluate()


def test_probability_outside_valid_range_raises_error(tmp_path):
    create_artifacts(tmp_path)

    data = pd.read_csv(
        tmp_path / "dispatch_test_predictions.csv"
    )
    data.loc[0, "late_probability"] = 1.5

    data.to_csv(
        tmp_path / "dispatch_test_predictions.csv",
        index=False,
    )

    with pytest.raises(ValueError, match="between 0 and 1"):
        DispatchPerformanceMonitor(
            artifact_dir=tmp_path
        ).evaluate()


def test_inconsistent_predictions_raise_error(tmp_path):
    create_artifacts(tmp_path)

    data = pd.read_csv(
        tmp_path / "dispatch_test_predictions.csv"
    )
    data.loc[0, "predicted_dispatch_late"] = 1

    data.to_csv(
        tmp_path / "dispatch_test_predictions.csv",
        index=False,
    )

    with pytest.raises(ValueError, match="do not match"):
        DispatchPerformanceMonitor(
            artifact_dir=tmp_path
        ).evaluate()


def test_inconsistent_thresholds_raise_error(tmp_path):
    create_artifacts(tmp_path)

    data = pd.read_csv(
        tmp_path / "dispatch_test_predictions.csv"
    )
    data.loc[0, "classification_threshold"] = 0.60

    data.to_csv(
        tmp_path / "dispatch_test_predictions.csv",
        index=False,
    )

    with pytest.raises(ValueError, match="Inconsistent"):
        DispatchPerformanceMonitor(
            artifact_dir=tmp_path
        ).evaluate()
