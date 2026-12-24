from pathlib import Path

import pandas as pd


class InventoryOptimizationPredictor:
    """Load historical inventory optimization outputs."""

    REQUIRED_FILES = {
        "recommendations": "final_inventory_recommendations.csv",
        "summary": "overall_simulation_summary.csv",
        "sensitivity": "inventory_sensitivity_analysis.csv",
    }

    REQUIRED_COLUMNS = {
        "recommendations": {
            "product_id",
            "abc_category",
            "avg_daily_demand",
            "safety_stock",
            "recommended_reorder_point",
            "initial_inventory",
            "service_level",
            "lost_sales",
            "stockout_days",
            "replenishment_orders",
            "inventory_action",
        },
        "summary": {
            "products_simulated",
            "total_demand",
            "fulfilled_demand",
            "lost_sales",
            "service_level_percentage",
            "products_with_stockouts",
            "total_stockout_days",
            "total_replenishment_orders",
        },
        "sensitivity": {
            "lead_time_days",
            "average_safety_stock",
            "average_reorder_point",
            "products_with_reorder_point_above_5",
        },
    }

    def __init__(self, artifact_dir: str | Path | None = None):
        project_root = Path(__file__).resolve().parents[4]

        self.artifact_dir = (
            Path(artifact_dir)
            if artifact_dir is not None
            else project_root / "data" / "processed" / "inventory_optimization"
        )

        self.data = self._load_artifacts()

    def _load_artifacts(self) -> dict[str, pd.DataFrame]:
        loaded = {}

        for name, filename in self.REQUIRED_FILES.items():
            path = self.artifact_dir / filename

            if not path.is_file():
                raise FileNotFoundError(
                    f"Inventory optimization artifact not found: {path}"
                )

            try:
                frame = pd.read_csv(path)
            except (OSError, pd.errors.ParserError, UnicodeDecodeError) as exc:
                raise ValueError(
                    f"Unable to read inventory optimization artifact: {filename}"
                ) from exc

            missing = self.REQUIRED_COLUMNS[name] - set(frame.columns)

            if missing:
                raise ValueError(
                    f"Invalid {filename}: missing columns {sorted(missing)}"
                )

            if frame.empty:
                raise ValueError(
                    f"Inventory optimization artifact is empty: {filename}"
                )

            loaded[name] = frame

        self._validate_data(loaded)
        return loaded

    @staticmethod
    def _validate_data(data: dict[str, pd.DataFrame]) -> None:
        recommendations = data["recommendations"]
        summary = data["summary"]
        sensitivity = data["sensitivity"]

        if summary.shape[0] != 1:
            raise ValueError(
                "Overall simulation summary must contain exactly one row."
            )

        if recommendations["product_id"].isna().any():
            raise ValueError("Recommendation product IDs cannot be null.")

        if recommendations["product_id"].duplicated().any():
            raise ValueError("Recommendation product IDs must be unique.")

        if not recommendations["abc_category"].isin(["A", "B", "C"]).all():
            raise ValueError("Invalid ABC category in recommendations.")

        numeric_columns = [
            "avg_daily_demand",
            "safety_stock",
            "recommended_reorder_point",
            "initial_inventory",
            "service_level",
            "lost_sales",
            "stockout_days",
            "replenishment_orders",
        ]

        for column in numeric_columns:
            values = pd.to_numeric(
                recommendations[column],
                errors="coerce",
            )

            if values.isna().any() or not values.map(
                lambda value: pd.notna(value) and abs(value) != float("inf")
            ).all():
                raise ValueError(
                    f"Invalid numeric values in recommendation column: {column}"
                )

            if (values < 0).any():
                raise ValueError(
                    f"Negative values are not allowed in column: {column}"
                )

        if not sensitivity["lead_time_days"].is_monotonic_increasing:
            raise ValueError("Sensitivity lead times must be ordered.")

    def get_summary(self) -> dict:
        return self.data["summary"].iloc[0].to_dict()

    def get_recommendations(
        self,
        category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[dict]:
        frame = self.data["recommendations"]

        if category is not None:
            frame = frame[
                frame["abc_category"] == category.upper()
            ]

        return (
            frame.iloc[offset:offset + limit]
            .to_dict(orient="records")
        )

    def get_recommendation(self, product_id: str) -> dict | None:
        frame = self.data["recommendations"]

        matches = frame[
            frame["product_id"].astype(str) == product_id
        ]

        if matches.empty:
            return None

        return matches.iloc[0].to_dict()

    def get_sensitivity(self) -> list[dict]:
        return self.data["sensitivity"].to_dict(orient="records")
