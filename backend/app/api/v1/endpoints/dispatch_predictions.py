from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.v1.endpoints.auth import require_role
from app.ml.prediction.dispatch_delay_predictor import DispatchDelayPredictor
from app.models.user import UserRole
from app.schemas.dispatch_prediction import (
    DispatchDelayPredictionRequest,
    DispatchDelayPredictionResponse,
)

router = APIRouter(
    prefix="/predictions",
    tags=["Predictions"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@lru_cache(maxsize=1)
def get_dispatch_predictor():
    """Load the model once and reuse it across requests."""
    return DispatchDelayPredictor()


@router.post(
    "/dispatch-delay",
    response_model=DispatchDelayPredictionResponse,
    status_code=status.HTTP_200_OK,
)
def predict_dispatch_delay(
    request: DispatchDelayPredictionRequest,
):
    try:
        predictor = get_dispatch_predictor()
        return predictor.predict(request.model_dump())

    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
