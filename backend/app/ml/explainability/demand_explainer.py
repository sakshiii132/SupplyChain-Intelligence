from pathlib import Path

import joblib
import pandas as pd


class DemandExplainer:
    """Explain the saved demand forecasting LinearRegression model."""

    def __init__(self, artifact_dir: Path | None = None):
        project_root = Path(__file__).resolve().parents[4]

        self.artifact_dir = (
            artifact_dir or project_root / "data" / "processed" / "demand_forecasting"
        )

        model_path = self.artifact_dir / "demand_forecasting_model.joblib"
        features_path = self.artifact_dir / "demand_forecasting_features.joblib"

        if not model_path.exists():
            raise FileNotFoundError(f"Model artifact not found: {model_path}")

        if not features_path.exists():
            raise FileNotFoundError(f"Feature artifact not found: {features_path}")

        self.model = joblib.load(model_path)
        self.features = joblib.load(features_path)

        if not hasattr(self.model, "coef_"):
            raise ValueError("The saved model does not expose linear coefficients.")

        if len(self.features) != len(self.model.coef_):
            raise ValueError("Feature count does not match model coefficient count.")

    def get_feature_importance(self) -> pd.DataFrame:
        """Return ranked coefficient-based feature importance."""

        importance = pd.DataFrame(
            {
                "feature": self.features,
                "coefficient": self.model.coef_,
                "absolute_coefficient": abs(self.model.coef_),
            }
        )

        importance["direction"] = importance["coefficient"].apply(
            lambda value: (
                "increases prediction"
                if value > 0
                else "decreases prediction"
                if value < 0
                else "no linear effect"
            )
        )

        importance = importance.sort_values(
            "absolute_coefficient",
            ascending=False,
        ).reset_index(drop=True)

        importance.insert(
            0,
            "importance_rank",
            range(1, len(importance) + 1),
        )

        return importance.round(4)

    def get_model_summary(self) -> dict:
        """Return basic model information."""

        importance = self.get_feature_importance()

        return {
            "model_type": type(self.model).__name__,
            "feature_count": len(self.features),
            "intercept": round(float(self.model.intercept_), 4),
            "top_features": importance.head(5).to_dict(orient="records"),
            "explanation_method": "Linear regression coefficients",
            "limitations": (
                "Coefficient magnitude depends on feature scale and does not "
                "establish causal influence."
            ),
        }
