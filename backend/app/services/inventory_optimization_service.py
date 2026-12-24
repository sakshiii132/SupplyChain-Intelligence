from app.ml.optimization.inventory_optimization_predictor import (
    InventoryOptimizationPredictor,
)
from fastapi import HTTPException, status


class InventoryOptimizationService:

    @staticmethod
    def get_summary(predictor: InventoryOptimizationPredictor):
        return predictor.get_summary()

    @staticmethod
    def get_recommendations(
        predictor: InventoryOptimizationPredictor,
        category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ):
        if category is not None:
            category = category.upper()

            if category not in {"A", "B", "C"}:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail="Category must be A, B, or C.",
                )

        if limit < 1 or limit > 500 or offset < 0:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Invalid pagination parameters.",
            )

        total = len(predictor.data["recommendations"])

        if category is not None:
            total = int(
                (
                    predictor.data["recommendations"]["abc_category"]
                    == category
                ).sum()
            )

        recommendations = predictor.get_recommendations(
            category=category,
            limit=limit,
            offset=offset,
        )

        return {
            "total": total,
            "limit": limit,
            "offset": offset,
            "recommendations": recommendations,
        }

    @staticmethod
    def get_recommendation(
        predictor: InventoryOptimizationPredictor,
        product_id: str,
    ):
        recommendation = predictor.get_recommendation(product_id)

        if recommendation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory recommendation not found.",
            )

        return recommendation

    @staticmethod
    def get_sensitivity(predictor: InventoryOptimizationPredictor):
        return {
            "scenarios": predictor.get_sensitivity(),
            "data_source": "Historical Olist inventory optimization artifacts",
            "note": (
                "These results are based on historical simulation assumptions. "
                "They are not live warehouse measurements or guaranteed outcomes."
            ),
        }
