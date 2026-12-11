from app.repositories.inventory_movement_repository import (
    InventoryMovementRepository,
)
from app.repositories.inventory_repository import InventoryRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.warehouse_repository import WarehouseRepository
from app.schemas.inventory import InventoryCreate, InventoryUpdate
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


class InventoryService:

    @staticmethod
    def create_inventory(db: Session, inventory_data: InventoryCreate):
        product = ProductRepository.get_by_id(db, inventory_data.product_id)

        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found.",
            )

        warehouse = WarehouseRepository.get_by_id(
            db, inventory_data.warehouse_id
        )

        if warehouse is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Warehouse not found.",
            )

        existing = InventoryRepository.get_by_product_and_warehouse(
            db,
            inventory_data.product_id,
            inventory_data.warehouse_id,
        )

        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Inventory record already exists for this "
                    "product and warehouse."
                ),
            )

        try:
            inventory = InventoryRepository.create(db, inventory_data)

            InventoryMovementRepository.create(
                db,
                {
                    "inventory_id": inventory.id,
                    "movement_type": "opening_balance",
                    "quantity_change": inventory.quantity_on_hand,
                    "reserved_change": inventory.reserved_quantity,
                    "quantity_before": 0,
                    "quantity_after": inventory.quantity_on_hand,
                    "reserved_before": 0,
                    "reserved_after": inventory.reserved_quantity,
                    "reference_number": "OPENING-BALANCE",
                    "notes": "Initial inventory balance.",
                },
            )

            db.commit()
            db.refresh(inventory)
            return inventory

        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Inventory record violates a database constraint.",
            ) from exc

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_inventory(db: Session, inventory_id: int):
        inventory = InventoryRepository.get_by_id(db, inventory_id)

        if inventory is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory record not found.",
            )

        return inventory

    @staticmethod
    def get_inventory_records(
        db: Session,
        skip: int = 0,
        limit: int = 50,
    ):
        if skip < 0 or limit < 1 or limit > 100:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Invalid pagination parameters.",
            )

        return InventoryRepository.get_all(db, skip, limit)

    @staticmethod
    def get_warehouse_inventory(db: Session, warehouse_id: int):
        warehouse = WarehouseRepository.get_by_id(db, warehouse_id)

        if warehouse is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Warehouse not found.",
            )

        return InventoryRepository.get_by_warehouse(db, warehouse_id)

    @staticmethod
    def update_inventory(
        db: Session,
        inventory_id: int,
        inventory_data: InventoryUpdate,
    ):
        inventory = InventoryService.get_inventory(db, inventory_id)
        update_data = inventory_data.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Provide at least one field to update.",
            )

        try:
            updated_inventory = InventoryRepository.update(
                db, inventory, inventory_data
            )
            db.commit()
            db.refresh(updated_inventory)
            return updated_inventory

        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Inventory update violates a database constraint.",
            ) from exc

    @staticmethod
    def delete_inventory(db: Session, inventory_id: int):
        inventory = InventoryService.get_inventory(db, inventory_id)

        try:
            InventoryRepository.delete(db, inventory)
            db.commit()

        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Inventory record cannot be deleted because "
                    "movement history or another database constraint "
                    "references it."
                ),
            ) from exc

        return {"message": "Inventory record deleted successfully."}
