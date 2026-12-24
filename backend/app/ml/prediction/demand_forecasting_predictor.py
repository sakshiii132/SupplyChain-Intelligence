from pathlib import Path

import joblib
import numpy as np
import pandas as pd


class DemandForecastingPredictor:
    """Generate recursive multi-day demand forecasts."""

    EXPECTED_FEATURES = [
        "day_of_week",
        "day_of_month",
        "month",
        "day_of_year",
        "is_weekend",
        "lag_1",
        "lag_7",
        "lag_14",
        "lag_28",
        "rolling_mean_7",
        "rolling_mean_14",
        "rolling_mean_28",
    ]

    def __init__(self, artifact_dir: Path | None = None):
        project_root = Path(__file__).resolve().parents[4]

        self.artifact_dir = (
            artifact_dir
            or project_root / "data" / "processed" / "demand_forecasting"
        )

        model_path = self.artifact_dir / "demand_forecasting_model.joblib"
        features_path = self.artifact_dir / "demand_forecasting_features.joblib"
        history_path = self.artifact_dir / "daily_demand.csv"

        for path in [model_path, features_path, history_path]:
            if not path.exists():
                raise FileNotFoundError(
                    f"Demand forecasting artifact not found: {path}"
                )

        self.model = joblib.load(model_path)
        self.features = joblib.load(features_path)

        self.history = pd.read_csv(
            history_path,
            parse_dates=["date"],
        )

        if not hasattr(self.model, "predict"):
            raise ValueError("Demand model must support predictions.")

        if list(self.features) != self.EXPECTED_FEATURES:
            raise ValueError("Demand model feature list is invalid.")

        if getattr(self.model, "n_features_in_", None) != len(self.features):
            raise ValueError("Model feature count does not match feature list.")

        required_columns = {"date", "demand"}

        if not required_columns.issubset(self.history.columns):
            raise ValueError("Historical demand file has invalid columns.")

        self.history = (
            self.history[["date", "demand"]]
            .sort_values("date")
            .reset_index(drop=True)
        )

        if self.history.empty or len(self.history) < 28:
            raise ValueError("At least 28 historical demand observations are required.")

        if self.history[["date", "demand"]].isnull().any().any():
            raise ValueError("Historical demand contains missing values.")

        if self.history["date"].duplicated().any():
            raise ValueError("Historical demand contains duplicate dates.")

        if not np.isfinite(self.history["demand"].to_numpy(dtype=float)).all():
            raise ValueError("Historical demand contains non-finite values.")

        if (self.history["demand"] < 0).any():
            raise ValueError("Historical demand cannot be negative.")

        date_differences = self.history["date"].diff().dropna()

        if not (date_differences == pd.Timedelta(days=1)).all():
            raise ValueError("Historical demand dates must be continuous.")

        self.history_start_date = self.history["date"].min().date()
        self.history_end_date = self.history["date"].max().date()

    def _build_features(self, forecast_date, history_values):
        """Build features using only observations before the forecast date."""

        values = np.asarray(history_values, dtype=float)

        return {
            "day_of_week": forecast_date.day_of_week,
            "day_of_month": forecast_date.day,
            "month": forecast_date.month,
            "day_of_year": forecast_date.day_of_year,
            "is_weekend": int(forecast_date.day_of_week >= 5),
            "lag_1": values[-1],
            "lag_7": values[-7],
            "lag_14": values[-14],
            "lag_28": values[-28],
            "rolling_mean_7": float(np.mean(values[-7:])),
            "rolling_mean_14": float(np.mean(values[-14:])),
            "rolling_mean_28": float(np.mean(values[-28:])),
        }

    def forecast(self, horizon_days: int = 14) -> dict:
        """Generate recursive forecasts for the requested number of days."""

        if isinstance(horizon_days, bool) or not isinstance(horizon_days, int):
            raise ValueError("Forecast horizon must be an integer.")

        if not 1 <= horizon_days <= 30:
            raise ValueError("Forecast horizon must be between 1 and 30 days.")

        history_values = self.history["demand"].astype(float).tolist()
        last_date = self.history["date"].iloc[-1]

        forecasts = []

        for day in range(1, horizon_days + 1):
            forecast_date = last_date + pd.Timedelta(days=day)

            feature_values = self._build_features(
                forecast_date,
                history_values,
            )

            input_data = pd.DataFrame(
                [[feature_values[name] for name in self.features]],
                columns=self.features,
            )

            prediction = float(self.model.predict(input_data)[0])

            if not np.isfinite(prediction):
                raise ValueError("Model returned a non-finite prediction.")

            prediction = max(0.0, prediction)

            forecasts.append(
                {
                    "date": forecast_date.date(),
                    "horizon_day": day,
                    "predicted_demand": round(prediction, 2),
                    "predicted_demand_rounded": int(round(prediction)),
                }
            )

            # Use the unrounded prediction for the next forecast day.
            history_values.append(prediction)

        return {
            "model_name": "Linear Regression",
            "model_task": "Daily aggregate demand forecasting",
            "horizon_days": horizon_days,
            "history_start_date": self.history_start_date,
            "history_end_date": self.history_end_date,
            "forecast": forecasts,
            "prediction_note": (
                "Forecasts are based on historical Olist Brazilian "
                "e-commerce data ending on 2018-08-24. This is a historical "
                "demonstration model, not a live demand forecast. "
                "Multi-day predictions are recursive, so later forecasts "
                "use earlier predicted values."
            ),
        }
