from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.v1.endpoints.auth import require_role
from app.core.database import get_db
from app.models.user import UserRole
from app.repositories.supplier_delivery_repository import SupplierDeliveryRepository
from app.schemas.supplier import (
    SupplierCreate,
    SupplierResponse,
    SupplierUpdate,
)
from app.schemas.supplier_performance import SupplierPerformanceResponse
from app.schemas.supplier_risk import SupplierRiskResponse
from app.services.supplier_delivery_service import SupplierDeliveryService
from app.services.supplier_risk_service import SupplierRiskService
from app.services.supplier_service import SupplierService

router = APIRouter(
    prefix="/suppliers",
    tags=["Suppliers"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@router.post(
    "/",
    response_model=SupplierResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def create_supplier(
    supplier_data: SupplierCreate,
    db: Session = Depends(get_db),
):
    return SupplierService.create_supplier(db, supplier_data)


@router.get("/count")
def get_supplier_count(
    db: Session = Depends(get_db),
):
    return {"total": SupplierService.count_suppliers(db)}


@router.get("/active-count")
def get_active_supplier_count(
    db: Session = Depends(get_db),
):
    return {"active": SupplierService.count_active_suppliers(db)}

@router.get("/filtered-count")
def get_filtered_supplier_count(
    search: str | None = Query(default=None, max_length=120),
    is_active: bool | None = Query(default=None),
    db: Session = Depends(get_db),
):
    total = SupplierService.count_suppliers(db, search, is_active)
    return {"total": total}


@router.get("/", response_model=list[SupplierResponse])
def get_suppliers(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    search: str | None = Query(default=None, max_length=120),
    is_active: bool | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return SupplierService.get_suppliers(
        db, skip, limit, search, is_active
    )


@router.get("/metrics-summary")
def get_supplier_metrics_summary(
    db: Session = Depends(get_db),
):
    return SupplierService.get_supplier_metrics_summary(db)


@router.get("/{supplier_id}", response_model=SupplierResponse)
def get_supplier(
    supplier_id: int,
    db: Session = Depends(get_db),
):
    return SupplierService.get_supplier(db, supplier_id)


@router.patch(
    "/{supplier_id}",
    response_model=SupplierResponse,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def update_supplier(
    supplier_id: int,
    supplier_data: SupplierUpdate,
    db: Session = Depends(get_db),
):
    return SupplierService.update_supplier(db, supplier_id, supplier_data)


@router.delete(
    "/{supplier_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def delete_supplier(
    supplier_id: int,
    db: Session = Depends(get_db),
):
    SupplierService.delete_supplier(db, supplier_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/{supplier_id}/performance",
    response_model=SupplierPerformanceResponse,
)
def get_supplier_performance(
    supplier_id: int,
    db: Session = Depends(get_db),
):
    return SupplierDeliveryService.get_supplier_performance(
        db,
        supplier_id,
    )


@router.get(
    "/{supplier_id}/risk",
    response_model=SupplierRiskResponse,
)
def get_supplier_risk(
    supplier_id: int,
    db: Session = Depends(get_db),
):
    SupplierService.get_supplier(db, supplier_id)

    deliveries = SupplierDeliveryRepository.get_all_by_supplier(
        db,
        supplier_id,
    )

    return SupplierRiskService.calculate_risk(deliveries)
