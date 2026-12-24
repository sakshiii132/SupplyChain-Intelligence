from functools import lru_cache

from fastapi import APIRouter, Depends, Query

from app.api.v1.endpoints.auth import require_role
from app.ml.optimization.inventory_optimization_predictor import (
    InventoryOptimizationPredictor,
)
from app.models.user import UserRole
from app.schemas.inventory_optimization import (
    InventoryOptimizationSummary,
    InventoryRecommendation,
    InventoryRecommendationList,
    InventorySensitivityResponse,
)
from app.services.inventory_optimization_service import (
    InventoryOptimizationService,
)

router = APIRouter(
    prefix="/optimization/inventory",
    tags=["Inventory Optimization"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@lru_cache(maxsize=1)
def get_inventory_optimization_predictor():
    """Load historical optimization artifacts once."""
    return InventoryOptimizationPredictor()


@router.get(
    "/summary",
    response_model=InventoryOptimizationSummary,
)
def get_optimization_summary():
    predictor = get_inventory_optimization_predictor()
    return InventoryOptimizationService.get_summary(predictor)


@router.get(
    "/recommendations",
    response_model=InventoryRecommendationList,
)
def get_inventory_recommendations(
    category: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    predictor = get_inventory_optimization_predictor()

    return InventoryOptimizationService.get_recommendations(
        predictor,
        category,
        limit,
        offset,
    )


@router.get(
    "/recommendations/{product_id}",
    response_model=InventoryRecommendation,
)
def get_inventory_recommendation(product_id: str):
    predictor = get_inventory_optimization_predictor()

    return InventoryOptimizationService.get_recommendation(
        predictor,
        product_id,
    )


@router.get(
    "/sensitivity",
    response_model=InventorySensitivityResponse,
)
def get_inventory_sensitivity():
    predictor = get_inventory_optimization_predictor()

    return InventoryOptimizationService.get_sensitivity(predictor)
