from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.v1.endpoints.auth import require_role
from app.ml.explainability.dispatch_explainer import DispatchExplainer
from app.models.user import UserRole
from app.schemas.explainability import (
    DispatchModelExplanationResponse,
)

router = APIRouter(
    prefix="/explainability/dispatch",
    tags=["Dispatch Model Explainability"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@lru_cache(maxsize=1)
def get_dispatch_explainer():
    return DispatchExplainer()


@router.get(
    "/model",
    response_model=DispatchModelExplanationResponse,
)
def explain_dispatch_model():
    try:
        return get_dispatch_explainer().get_model_summary()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
