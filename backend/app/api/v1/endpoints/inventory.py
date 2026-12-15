from datetime import datetime

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.v1.endpoints.auth import require_role
from app.core.database import get_db
from app.models.user import UserRole
from app.schemas.inventory import (
    InventoryCreate,
    InventoryResponse,
    InventoryUpdate,
)
from app.schemas.inventory_movement import (
    InventoryMovementResponse,
    StockMovementRequest,
)
from app.services.inventory_movement_service import (
    InventoryMovementService,
)
from app.services.inventory_service import InventoryService

router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@router.post(
    "/",
    response_model=InventoryResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def create_inventory(
    inventory_data: InventoryCreate,
    db: Session = Depends(get_db),
):
    return InventoryService.create_inventory(db, inventory_data)


@router.get("/", response_model=list[InventoryResponse])
def get_inventory_records(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return InventoryService.get_inventory_records(db, skip, limit)


@router.get(
    "/{inventory_id}/movements",
    response_model=list[InventoryMovementResponse],
)
def get_inventory_movement_history(
    inventory_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    movement_type: str | None = Query(default=None),
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return InventoryMovementService.get_movement_history(
        db=db,
        inventory_id=inventory_id,
        skip=skip,
        limit=limit,
        movement_type=movement_type,
        start_date=start_date,
        end_date=end_date,
    )


def _apply_movement(
    inventory_id: int,
    movement_type: str,
    movement_data: StockMovementRequest,
    db: Session,
):
    return InventoryMovementService.apply_movement(
        db=db,
        inventory_id=inventory_id,
        movement_type=movement_type,
        quantity=movement_data.quantity,
        reference_number=movement_data.reference_number,
        notes=movement_data.notes,
    )


@router.post(
    "/{inventory_id}/movements/stock-in",
    response_model=InventoryMovementResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def stock_in(
    inventory_id: int,
    movement_data: StockMovementRequest,
    db: Session = Depends(get_db),
):
    return _apply_movement(inventory_id, "stock_in", movement_data, db)


@router.post(
    "/{inventory_id}/movements/stock-out",
    response_model=InventoryMovementResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def stock_out(
    inventory_id: int,
    movement_data: StockMovementRequest,
    db: Session = Depends(get_db),
):
    return _apply_movement(inventory_id, "stock_out", movement_data, db)


@router.post(
    "/{inventory_id}/movements/adjustment-in",
    response_model=InventoryMovementResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def adjustment_in(
    inventory_id: int,
    movement_data: StockMovementRequest,
    db: Session = Depends(get_db),
):
    return _apply_movement(inventory_id, "adjustment_in", movement_data, db)


@router.post(
    "/{inventory_id}/movements/adjustment-out",
    response_model=InventoryMovementResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def adjustment_out(
    inventory_id: int,
    movement_data: StockMovementRequest,
    db: Session = Depends(get_db),
):
    return _apply_movement(inventory_id, "adjustment_out", movement_data, db)


@router.post(
    "/{inventory_id}/movements/reserve",
    response_model=InventoryMovementResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def reserve_stock(
    inventory_id: int,
    movement_data: StockMovementRequest,
    db: Session = Depends(get_db),
):
    return _apply_movement(inventory_id, "reserve", movement_data, db)


@router.post(
    "/{inventory_id}/movements/release",
    response_model=InventoryMovementResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def release_stock(
    inventory_id: int,
    movement_data: StockMovementRequest,
    db: Session = Depends(get_db),
):
    return _apply_movement(inventory_id, "release", movement_data, db)


@router.get("/{inventory_id}", response_model=InventoryResponse)
def get_inventory(
    inventory_id: int,
    db: Session = Depends(get_db),
):
    return InventoryService.get_inventory(db, inventory_id)


@router.patch(
    "/{inventory_id}",
    response_model=InventoryResponse,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def update_inventory(
    inventory_id: int,
    inventory_data: InventoryUpdate,
    db: Session = Depends(get_db),
):
    return InventoryService.update_inventory(db, inventory_id, inventory_data)


@router.delete(
    "/{inventory_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def delete_inventory(
    inventory_id: int,
    db: Session = Depends(get_db),
):
    InventoryService.delete_inventory(db, inventory_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/warehouse/{warehouse_id}",
    response_model=list[InventoryResponse],
)
def get_warehouse_inventory(
    warehouse_id: int,
    db: Session = Depends(get_db),
):
    return InventoryService.get_warehouse_inventory(db, warehouse_id)
