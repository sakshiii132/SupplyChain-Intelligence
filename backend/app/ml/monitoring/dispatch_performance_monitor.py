import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


class DispatchPerformanceMonitor:
    """Evaluate dispatch-delay performance using saved test predictions."""

    REQUIRED_COLUMNS = {
        "actual_dispatch_late",
        "predicted_dispatch_late",
        "late_probability",
        "classification_threshold",
    }

    def __init__(self, artifact_dir: Path | None = None):
        project_root = Path(__file__).resolve().parents[4]

        self.artifact_dir = (
            artifact_dir
            or project_root / "data" / "processed" / "supplier_delay"
        )

        self.prediction_path = (
            self.artifact_dir / "dispatch_test_predictions.csv"
        )
        self.metadata_path = (
            self.artifact_dir / "dispatch_monitoring_metadata.json"
        )

    def evaluate(self) -> dict:
        if not self.prediction_path.exists():
            raise FileNotFoundError(self.prediction_path)

        if not self.metadata_path.exists():
            raise FileNotFoundError(self.metadata_path)

        with self.metadata_path.open(encoding="utf-8") as file:
            metadata = json.load(file)

        data = pd.read_csv(self.prediction_path)

        if not self.REQUIRED_COLUMNS.issubset(data.columns):
            raise ValueError(
                "Dispatch prediction file is missing required columns."
            )

        actual = data["actual_dispatch_late"].to_numpy(dtype=int)
        predicted = data["predicted_dispatch_late"].to_numpy(dtype=int)
        probabilities = data["late_probability"].to_numpy(dtype=float)
        thresholds = data["classification_threshold"].to_numpy(dtype=float)

        if len(actual) < 2:
            raise ValueError("At least two observations are required.")

        if not (
            np.isfinite(actual).all()
            and np.isfinite(predicted).all()
            and np.isfinite(probabilities).all()
            and np.isfinite(thresholds).all()
        ):
            raise ValueError("Dispatch prediction data contains non-finite values.")

        if not np.isin(actual, [0, 1]).all():
            raise ValueError("Actual dispatch labels must be binary.")

        if not np.isin(predicted, [0, 1]).all():
            raise ValueError("Predicted dispatch labels must be binary.")

        if not np.isin(probabilities, [*probabilities]).all():
            raise ValueError("Invalid probability values.")

        if (probabilities < 0).any() or (probabilities > 1).any():
            raise ValueError("Late probabilities must be between 0 and 1.")

        if (thresholds <= 0).any() or (thresholds >= 1).any():
            raise ValueError("Classification thresholds must be between 0 and 1.")

        if not np.allclose(thresholds, thresholds[0]):
            raise ValueError("Inconsistent classification thresholds.")

        threshold = float(thresholds[0])

        expected_predictions = (probabilities >= threshold).astype(int)

        if not np.array_equal(predicted, expected_predictions):
            raise ValueError(
                "Predicted labels do not match saved probabilities "
                "and classification threshold."
            )

        if len(np.unique(actual)) < 2:
            raise ValueError(
                "Both on-time and late dispatch labels are required."
            )

        if len(actual) != metadata["test_samples"]:
            raise ValueError(
                "Prediction observation count does not match metadata."
            )

        tn, fp, fn, tp = confusion_matrix(
            actual,
            predicted,
            labels=[0, 1],
        ).ravel()

        return {
            "model_name": metadata["model_name"],
            "evaluation_source": metadata["evaluation_source"],
            "observations": int(len(actual)),
            "classification_threshold": round(threshold, 6),
            "accuracy": round(float(accuracy_score(actual, predicted)), 4),
            "balanced_accuracy": round(
                float(balanced_accuracy_score(actual, predicted)), 4
            ),
            "precision": round(
                float(precision_score(actual, predicted, zero_division=0)), 4
            ),
            "recall": round(
                float(recall_score(actual, predicted, zero_division=0)), 4
            ),
            "f1_score": round(
                float(f1_score(actual, predicted, zero_division=0)), 4
            ),
            "roc_auc": round(float(roc_auc_score(actual, probabilities)), 4),
            "pr_auc": round(
                float(average_precision_score(actual, probabilities)), 4
            ),
            "actual_late_rate_pct": round(float(actual.mean() * 100), 4),
            "predicted_late_rate_pct": round(
                float(predicted.mean() * 100), 4
            ),
            "true_negatives": int(tn),
            "false_positives": int(fp),
            "false_negatives": int(fn),
            "true_positives": int(tp),
            "status": "baseline_recorded",
            "note": (
                "Metrics are calculated from the reproduced untouched "
                "chronological test set. This is a historical offline "
                "baseline, not live production performance monitoring."
            ),
        }
