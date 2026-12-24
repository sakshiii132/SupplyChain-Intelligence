import joblib
import numpy as np
import pandas as pd
import pytest
from app.ml.prediction.demand_forecasting_predictor import (
    DemandForecastingPredictor,
)


class FakeDemandModel:
    n_features_in_ = 12

    def predict(self, input_data):
        return np.array([150.5])


@pytest.fixture
def predictor(tmp_path):
    features = DemandForecastingPredictor.EXPECTED_FEATURES

    joblib.dump(FakeDemandModel(), tmp_path / "demand_forecasting_model.joblib")
    joblib.dump(features, tmp_path / "demand_forecasting_features.joblib")

    history = pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=35, freq="D"),
            "demand": np.arange(100, 135, dtype=float),
        }
    )
    history.to_csv(tmp_path / "daily_demand.csv", index=False)

    return DemandForecastingPredictor(artifact_dir=tmp_path)


def test_forecast_dates_are_consecutive(predictor):
    result = predictor.forecast(horizon_days=7)

    dates = [item["date"] for item in result["forecast"]]

    assert len(dates) == 7
    assert dates[0] == pd.Timestamp("2024-02-05").date()
    assert dates[-1] == pd.Timestamp("2024-02-11").date()
    assert all(
        dates[index] - dates[index - 1] == pd.Timedelta(days=1)
        for index in range(1, len(dates))
    )


def test_forecast_values_are_finite_and_non_negative(predictor):
    result = predictor.forecast(horizon_days=14)

    for item in result["forecast"]:
        assert np.isfinite(item["predicted_demand"])
        assert item["predicted_demand"] >= 0
        assert item["predicted_demand_rounded"] >= 0


def test_forecast_respects_requested_horizon(predictor):
    result = predictor.forecast(horizon_days=3)

    assert result["horizon_days"] == 3
    assert len(result["forecast"]) == 3
    assert [item["horizon_day"] for item in result["forecast"]] == [1, 2, 3]


@pytest.mark.parametrize(
    "horizon_days",
    [0, 31, -1, 1.5, "14", True, None],
)
def test_forecast_rejects_invalid_horizon(predictor, horizon_days):
    with pytest.raises(ValueError):
        predictor.forecast(horizon_days=horizon_days)
