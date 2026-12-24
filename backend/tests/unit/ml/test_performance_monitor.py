import joblib
import numpy as np
import pandas as pd
import pytest
from app.ml.monitoring.performance_monitor import PerformanceMonitor
from sklearn.linear_model import LinearRegression


def create_artifacts(tmp_path, actual=None, predicted=None):
    actual = actual if actual is not None else [100, 200, 300]
    predicted = predicted if predicted is not None else [110, 190, 320]

    pd.DataFrame({
        "actual_demand": actual,
        "predicted_demand": predicted,
    }).to_csv(tmp_path / "test_predictions.csv", index=False)

    model = LinearRegression()
    model.fit([[1], [2], [3]], [10, 20, 30])
    joblib.dump(model, tmp_path / "demand_forecasting_model.joblib")


def test_evaluate_returns_correct_metrics(tmp_path):
    create_artifacts(tmp_path)

    result = PerformanceMonitor(artifact_dir=tmp_path).evaluate()

    assert result["model"] == "LinearRegression"
    assert result["observations"] == 3
    assert result["mae"] == pytest.approx(13.3333, abs=0.0001)
    assert result["prediction_bias"] == pytest.approx(6.6667, abs=0.0001)
    assert result["status"] == "baseline_recorded"


def test_missing_prediction_file_raises_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        PerformanceMonitor(artifact_dir=tmp_path).evaluate()


def test_missing_model_file_raises_error(tmp_path):
    pd.DataFrame({
        "actual_demand": [100, 200],
        "predicted_demand": [110, 190],
    }).to_csv(tmp_path / "test_predictions.csv", index=False)

    with pytest.raises(FileNotFoundError):
        PerformanceMonitor(artifact_dir=tmp_path).evaluate()


def test_missing_required_columns_raises_error(tmp_path):
    create_artifacts(tmp_path)
    pd.DataFrame({"actual": [100, 200]}).to_csv(
        tmp_path / "test_predictions.csv", index=False
    )

    with pytest.raises(ValueError, match="required columns"):
        PerformanceMonitor(artifact_dir=tmp_path).evaluate()


def test_non_finite_values_raise_error(tmp_path):
    create_artifacts(tmp_path, predicted=[110, np.inf, 320])

    with pytest.raises(ValueError, match="non-finite"):
        PerformanceMonitor(artifact_dir=tmp_path).evaluate()


def test_negative_demand_raises_error(tmp_path):
    create_artifacts(tmp_path, actual=[100, -10, 300])

    with pytest.raises(ValueError, match="non-negative"):
        PerformanceMonitor(artifact_dir=tmp_path).evaluate()


def test_insufficient_observations_raise_error(tmp_path):
    create_artifacts(tmp_path, actual=[100], predicted=[110])

    with pytest.raises(ValueError, match="two observations"):
        PerformanceMonitor(artifact_dir=tmp_path).evaluate()


def test_zero_actual_demand_handles_mape(tmp_path):
    create_artifacts(tmp_path, actual=[0, 100], predicted=[10, 110])

    result = PerformanceMonitor(artifact_dir=tmp_path).evaluate()

    assert result["mape_pct"] == pytest.approx(10.0)
    assert result["wape_pct"] == pytest.approx(20.0)

def test_all_zero_actual_demand_returns_null_percentage_metrics(tmp_path):
    create_artifacts(
        tmp_path,
        actual=[0, 0, 0],
        predicted=[0, 0, 0],
    )

    result = PerformanceMonitor(artifact_dir=tmp_path).evaluate()

    assert result["mape_pct"] is None
    assert result["wape_pct"] is None
    assert result["mae"] == 0
    assert result["rmse"] == 0
