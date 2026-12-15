import numpy as np
import pandas as pd
import pytest
from app.ml.monitoring.drift_monitor import DemandDriftMonitor


def test_equal_chronological_windows(tmp_path):
    data = pd.DataFrame({"demand": list(range(1, 21))})
    data.to_csv(tmp_path / "daily_demand.csv", index=False)

    result = DemandDriftMonitor(artifact_dir=tmp_path).evaluate()

    assert result["reference_observations"] == 10
    assert result["current_observations"] == 10
    assert result["reference_mean"] == 5.5
    assert result["current_mean"] == 15.5


def test_psi_is_zero_for_identical_distributions():
    values = np.array([1, 2, 3, 4, 5] * 10)

    psi = DemandDriftMonitor._calculate_psi(values, values)

    assert psi == pytest.approx(0.0)


def test_psi_detects_distribution_change():
    reference = np.random.default_rng(42).normal(10, 2, 500)
    current = np.random.default_rng(43).normal(30, 2, 500)

    psi = DemandDriftMonitor._calculate_psi(reference, current)

    assert psi > 0.25


def test_critical_status_for_large_drift(tmp_path):
    demand = list(range(1, 51)) + list(range(200, 250))
    pd.DataFrame({"demand": demand}).to_csv(
        tmp_path / "daily_demand.csv", index=False
    )

    result = DemandDriftMonitor(artifact_dir=tmp_path).evaluate()

    assert result["status"] == "critical"


def test_missing_file_raises_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        DemandDriftMonitor(artifact_dir=tmp_path).evaluate()


def test_missing_demand_column_raises_error(tmp_path):
    pd.DataFrame({"sales": [1, 2, 3]}).to_csv(
        tmp_path / "daily_demand.csv", index=False
    )

    with pytest.raises(ValueError, match="demand column"):
        DemandDriftMonitor(artifact_dir=tmp_path).evaluate()


def test_negative_demand_raises_error(tmp_path):
    pd.DataFrame({"demand": [1, 2, -1, 4] * 5}).to_csv(
        tmp_path / "daily_demand.csv", index=False
    )

    with pytest.raises(ValueError, match="non-negative"):
        DemandDriftMonitor(artifact_dir=tmp_path).evaluate()


def test_invalid_reference_fraction_raises_error():
    with pytest.raises(ValueError, match="reference_fraction"):
        DemandDriftMonitor(reference_fraction=1.0)
