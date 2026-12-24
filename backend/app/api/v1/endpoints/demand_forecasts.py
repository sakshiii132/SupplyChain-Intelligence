from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.v1.endpoints.auth import require_role
from app.ml.prediction.demand_forecasting_predictor import (
    DemandForecastingPredictor,
)
from app.models.user import UserRole
from app.schemas.demand_forecasting import (
    DemandForecastingRequest,
    DemandForecastingResponse,
)

router = APIRouter(
    prefix="/forecasts",
    tags=["Demand Forecasting"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@lru_cache(maxsize=1)
def get_demand_forecasting_predictor():
    """Load the demand forecasting model once and reuse it."""
    return DemandForecastingPredictor()


@router.post(
    "/demand",
    response_model=DemandForecastingResponse,
    status_code=status.HTTP_200_OK,
)
def forecast_demand(request: DemandForecastingRequest):
    try:
        predictor = get_demand_forecasting_predictor()
        return predictor.forecast(request.horizon_days)

    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
