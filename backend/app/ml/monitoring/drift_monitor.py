from pathlib import Path

import numpy as np
import pandas as pd


class DemandDriftMonitor:
    """Detect changes in demand distribution using historical reference data."""

    def __init__(
        self,
        artifact_dir: Path | None = None,
        reference_fraction: float = 0.70,
        warning_threshold: float = 0.10,
        critical_threshold: float = 0.25,
    ):
        project_root = Path(__file__).resolve().parents[4]
        self.artifact_dir = artifact_dir or project_root / "data" / "processed" / "demand_forecasting"
        self.history_path = self.artifact_dir / "daily_demand_history.csv"
        self.reference_fraction = reference_fraction
        self.warning_threshold = warning_threshold
        self.critical_threshold = critical_threshold

        if not 0 < reference_fraction < 1:
            raise ValueError("reference_fraction must be between 0 and 1.")
        if warning_threshold <= 0:
            raise ValueError("warning_threshold must be positive.")
        if critical_threshold <= warning_threshold:
            raise ValueError("critical_threshold must exceed warning_threshold.")

    @staticmethod
    def _calculate_psi(reference, current, bins=10):
        reference = np.asarray(reference, dtype=float)
        current = np.asarray(current, dtype=float)

        edges = np.unique(np.quantile(reference, np.linspace(0, 1, bins + 1)))

        if len(edges) < 2:
            return 0.0

        edges[0] = -np.inf
        edges[-1] = np.inf

        reference_counts, _ = np.histogram(reference, bins=edges)
        current_counts, _ = np.histogram(current, bins=edges)

        reference_pct = np.maximum(reference_counts / len(reference), 0.0001)
        current_pct = np.maximum(current_counts / len(current), 0.0001)

        return float(np.sum(
            (current_pct - reference_pct)
            * np.log(current_pct / reference_pct)
        ))

    def evaluate(self) -> dict:
        if not self.history_path.exists():
            raise FileNotFoundError(self.history_path)

        data = pd.read_csv(self.history_path)

        if "demand" not in data.columns:
            raise ValueError("Demand history must contain a demand column.")

        demand = pd.to_numeric(data["demand"], errors="coerce").dropna()

        if len(demand) < 20:
            raise ValueError("At least 20 valid demand observations are required.")

        if (demand < 0).any() or not np.isfinite(demand).all():
            raise ValueError("Demand must contain finite, non-negative values.")

        split_index = int(len(demand) * self.reference_fraction)
        reference = demand.iloc[:split_index].to_numpy()
        current = demand.iloc[split_index:].to_numpy()

        psi = self._calculate_psi(reference, current)
        reference_mean = float(np.mean(reference))
        current_mean = float(np.mean(current))

        mean_shift_pct = (
            ((current_mean - reference_mean) / abs(reference_mean)) * 100
            if reference_mean != 0 else None
        )

        reference_std = float(np.std(reference))
        current_std = float(np.std(current))

        if psi >= self.critical_threshold:
            status = "critical"
        elif psi >= self.warning_threshold:
            status = "warning"
        else:
            status = "stable"

        return {
            "metric": "Daily demand distribution drift",
            "reference_observations": len(reference),
            "current_observations": len(current),
            "reference_mean": round(reference_mean, 4),
            "current_mean": round(current_mean, 4),
            "mean_shift_pct": round(mean_shift_pct, 4) if mean_shift_pct is not None else None,
            "reference_std": round(reference_std, 4),
            "current_std": round(current_std, 4),
            "psi": round(psi, 4),
            "status": status,
            "thresholds": {
                "warning": self.warning_threshold,
                "critical": self.critical_threshold,
            },
            "note": (
                "This compares two chronological portions of historical "
                "data. It is a retrospective drift check, not live monitoring."
            ),
        }
