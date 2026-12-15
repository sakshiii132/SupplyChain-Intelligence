from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.v1.endpoints.auth import require_role
from app.core.database import get_db
from app.models.user import UserRole
from app.schemas.supplier_delivery import (
    SupplierDeliveryCreate,
    SupplierDeliveryResponse,
    SupplierDeliveryUpdate,
)
from app.services.supplier_delivery_service import SupplierDeliveryService

router = APIRouter(
    prefix="/suppliers/{supplier_id}/deliveries",
    tags=["Supplier Deliveries"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@router.post(
    "/",
    response_model=SupplierDeliveryResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def create_supplier_delivery(
    supplier_id: int,
    delivery_data: SupplierDeliveryCreate,
    db: Session = Depends(get_db),
):
    return SupplierDeliveryService.create_delivery(
        db,
        supplier_id,
        delivery_data,
    )


@router.get("/", response_model=list[SupplierDeliveryResponse])
def get_supplier_deliveries(
    supplier_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    delivery_status: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    return SupplierDeliveryService.get_deliveries(
        db,
        supplier_id,
        skip,
        limit,
        delivery_status,
    )


@router.get(
    "/{delivery_id}",
    response_model=SupplierDeliveryResponse,
)
def get_supplier_delivery(
    supplier_id: int,
    delivery_id: int,
    db: Session = Depends(get_db),
):
    return SupplierDeliveryService.get_delivery(
        db,
        supplier_id,
        delivery_id,
    )


@router.patch(
    "/{delivery_id}",
    response_model=SupplierDeliveryResponse,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def update_supplier_delivery(
    supplier_id: int,
    delivery_id: int,
    delivery_data: SupplierDeliveryUpdate,
    db: Session = Depends(get_db),
):
    return SupplierDeliveryService.update_delivery(
        db,
        supplier_id,
        delivery_id,
        delivery_data,
    )
