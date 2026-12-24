import json
from pathlib import Path

import joblib
import pandas as pd


class DispatchDelayPredictor:
    """Load the trained Random Forest pipeline and predict dispatch delays."""

    def __init__(self, artifact_dir: Path | None = None):
        project_root = Path(__file__).resolve().parents[4]

        self.artifact_dir = (
            artifact_dir
            or project_root
            / "notebooks"
            / "supplier_risk"
            / "models"
            / "supplier_risk"
        )

        model_path = self.artifact_dir / "random_forest_dispatch_delay.joblib"
        metadata_path = (
            self.artifact_dir / "random_forest_dispatch_delay_metadata.json"
        )

        if not model_path.exists():
            raise FileNotFoundError(f"Dispatch model not found: {model_path}")

        if not metadata_path.exists():
            raise FileNotFoundError(f"Model metadata not found: {metadata_path}")

        self.model = joblib.load(model_path)

        with metadata_path.open(encoding="utf-8") as file:
            self.metadata = json.load(file)

        self.features = self.metadata["features"]
        self.threshold = float(
            self.metadata["classification_threshold"]
        )

        if not hasattr(self.model, "predict_proba"):
            raise ValueError("Model must support probability predictions.")

        if list(self.model.feature_names_in_) != self.features:
            raise ValueError(
                "Model features do not match the metadata feature list."
            )

        if not 0 < self.threshold < 1:
            raise ValueError("Invalid classification threshold.")

    def predict(self, feature_values: dict) -> dict:
        """Predict dispatch-delay probability for one order."""

        missing = set(self.features) - set(feature_values)

        if missing:
            raise ValueError(
                f"Missing required features: {sorted(missing)}"
            )

        values = pd.DataFrame(
            [[feature_values[name] for name in self.features]],
            columns=self.features,
        )

        probability = float(self.model.predict_proba(values)[0][1])
        prediction = int(probability >= self.threshold)

        return {
            "predicted_dispatch_late": bool(prediction),
            "late_probability": round(probability, 4),
            "classification_threshold": self.threshold,
            "risk_level": (
                "high" if prediction else "lower"
            ),
            "model_name": self.metadata["model_name"],
            "model_task": self.metadata["task"],
            "prediction_note": (
                "This is a statistical prediction, not a guarantee. "
                "Historical test precision was "
                f"{self.metadata['test_metrics']['Precision']:.3f}."
            ),
        }
