from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.v1.endpoints.auth import require_role
from app.ml.explainability.demand_explainer import DemandExplainer
from app.ml.explainability.prediction_explainer import PredictionExplainer
from app.models.user import UserRole
from app.schemas.explainability import (
    DemandModelExplanationResponse,
    DemandPredictionExplanationRequest,
    DemandPredictionExplanationResponse,
)

router = APIRouter(
    prefix="/explainability/demand",
    tags=["Model Explainability"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@lru_cache(maxsize=1)
def get_demand_explainer():
    return DemandExplainer()


@lru_cache(maxsize=1)
def get_prediction_explainer():
    return PredictionExplainer()


@router.get(
    "/model",
    response_model=DemandModelExplanationResponse,
)
def explain_demand_model():
    try:
        return get_demand_explainer().get_model_summary()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.post(
    "/prediction",
    response_model=DemandPredictionExplanationResponse,
)
def explain_demand_prediction(
    request: DemandPredictionExplanationRequest,
):
    try:
        return get_prediction_explainer().explain(
            request.model_dump()
        )
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
