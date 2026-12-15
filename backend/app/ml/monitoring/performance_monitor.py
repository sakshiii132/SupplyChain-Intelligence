from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


class PerformanceMonitor:
    """Evaluate demand forecasting performance from saved predictions."""

    def __init__(self, artifact_dir: Path | None = None):
        project_root = Path(__file__).resolve().parents[4]

        self.artifact_dir = (
            artifact_dir
            or project_root / "data" / "processed" / "demand_forecasting"
        )

        self.prediction_path = self.artifact_dir / "test_predictions.csv"

    def evaluate(self) -> dict:
        if not self.prediction_path.exists():
            raise FileNotFoundError(self.prediction_path)

        data = pd.read_csv(self.prediction_path)

        required = {"actual_demand", "predicted_demand"}
        if not required.issubset(data.columns):
            raise ValueError("Prediction file is missing required columns.")

        actual = data["actual_demand"].to_numpy(dtype=float)
        predicted = data["predicted_demand"].to_numpy(dtype=float)

        if not np.isfinite(actual).all() or not np.isfinite(predicted).all():
            raise ValueError("Prediction data contains non-finite values.")

        if len(actual) < 2:
            raise ValueError("At least two observations are required.")

        errors = predicted - actual
        nonzero_actual = actual != 0

        mae = mean_absolute_error(actual, predicted)
        rmse = np.sqrt(mean_squared_error(actual, predicted))
        r2 = r2_score(actual, predicted)

        mape = (
            np.mean(np.abs(errors[nonzero_actual] / actual[nonzero_actual])) * 100
            if nonzero_actual.any()
            else None
        )

        wape = (
            np.sum(np.abs(errors)) / np.sum(np.abs(actual)) * 100
            if np.sum(np.abs(actual)) > 0
            else None
        )

        return {
            "model": "LinearRegression",
            "evaluation_source": "Saved chronological test predictions",
            "observations": int(len(actual)),
            "mae": round(float(mae), 4),
            "rmse": round(float(rmse), 4),
            "r2": round(float(r2), 4),
            "mape_pct": round(float(mape), 4) if mape is not None else None,
            "wape_pct": round(float(wape), 4) if wape is not None else None,
            "prediction_bias": round(float(np.mean(errors)), 4),
            "actual_mean": round(float(np.mean(actual)), 4),
            "predicted_mean": round(float(np.mean(predicted)), 4),
            "status": "baseline_recorded",
            "note": (
                "These metrics describe the saved historical test set. "
                "They are not a live performance measurement."
            ),
        }
