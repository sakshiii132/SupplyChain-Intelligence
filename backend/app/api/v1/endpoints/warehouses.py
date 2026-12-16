from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.v1.endpoints.auth import require_role
from app.core.database import get_db
from app.models.user import UserRole
from app.schemas.warehouse import (
    WarehouseCreate,
    WarehouseResponse,
    WarehouseUpdate,
)
from app.services.warehouse_service import WarehouseService

router = APIRouter(
    prefix="/warehouses",
    tags=["Warehouses"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@router.post(
    "/",
    response_model=WarehouseResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def create_warehouse(
    warehouse_data: WarehouseCreate,
    db: Session = Depends(get_db),
):
    return WarehouseService.create_warehouse(db, warehouse_data)


@router.get("/", response_model=list[WarehouseResponse])
def get_warehouses(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return WarehouseService.get_warehouses(db, skip, limit)


@router.get("/{warehouse_id}", response_model=WarehouseResponse)
def get_warehouse(
    warehouse_id: int,
    db: Session = Depends(get_db),
):
    return WarehouseService.get_warehouse(db, warehouse_id)


@router.patch(
    "/{warehouse_id}",
    response_model=WarehouseResponse,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def update_warehouse(
    warehouse_id: int,
    warehouse_data: WarehouseUpdate,
    db: Session = Depends(get_db),
):
    return WarehouseService.update_warehouse(db, warehouse_id, warehouse_data)


@router.delete(
    "/{warehouse_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def delete_warehouse(
    warehouse_id: int,
    db: Session = Depends(get_db),
):
    WarehouseService.delete_warehouse(db, warehouse_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
