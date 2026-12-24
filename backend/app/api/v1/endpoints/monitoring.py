from fastapi import APIRouter, Depends, HTTPException, status

from app.api.v1.endpoints.auth import require_role
from app.ml.monitoring.dispatch_performance_monitor import DispatchPerformanceMonitor
from app.ml.monitoring.drift_monitor import DemandDriftMonitor
from app.ml.monitoring.performance_monitor import PerformanceMonitor
from app.models.user import UserRole
from app.schemas.monitoring.monitoring import (
    DemandDriftResponse,
    DispatchPerformanceMonitoringResponse,
    PerformanceMonitoringResponse,
)

router = APIRouter(
    prefix="/monitoring",
    tags=["Monitoring"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@router.get(
    "/performance",
    response_model=PerformanceMonitoringResponse,
)
def get_performance_metrics():
    try:
        return PerformanceMonitor().evaluate()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.get(
    "/drift",
    response_model=DemandDriftResponse,
)
def get_demand_drift():
    try:
        return DemandDriftMonitor().evaluate()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.get(
    "/dispatch-performance",
    response_model=DispatchPerformanceMonitoringResponse,
)
def get_dispatch_performance_metrics():
    try:
        return DispatchPerformanceMonitor().evaluate()
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
