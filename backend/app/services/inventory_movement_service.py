from app.repositories.inventory_movement_repository import (
    InventoryMovementRepository,
)
from app.repositories.inventory_repository import InventoryRepository
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


class InventoryMovementService:

    MOVEMENT_TYPES = {
        "stock_in",
        "stock_out",
        "adjustment_in",
        "adjustment_out",
        "reserve",
        "release",
    }

    @staticmethod
    def apply_movement(
        db: Session,
        inventory_id: int,
        movement_type: str,
        quantity: int,
        reference_number: str | None = None,
        notes: str | None = None,
    ):
        if movement_type not in InventoryMovementService.MOVEMENT_TYPES:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Invalid inventory movement type.",
            )

        if quantity <= 0:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Movement quantity must be greater than zero.",
            )

        inventory = (
            InventoryMovementRepository.get_inventory_for_update(
                db,
                inventory_id,
            )
        )

        if inventory is None:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory record not found.",
            )

        quantity_before = inventory.quantity_on_hand
        reserved_before = inventory.reserved_quantity

        quantity_change = 0
        reserved_change = 0

        if movement_type in {"stock_in", "adjustment_in"}:
            quantity_change = quantity

        elif movement_type in {"stock_out", "adjustment_out"}:
            available_quantity = quantity_before - reserved_before

            if quantity > available_quantity:
                db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail=(
                        "Insufficient available stock. "
                        f"Available: {available_quantity}."
                    ),
                )

            quantity_change = -quantity

        elif movement_type == "reserve":
            available_quantity = quantity_before - reserved_before

            if quantity > available_quantity:
                db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail=(
                        "Cannot reserve more than available stock. "
                        f"Available: {available_quantity}."
                    ),
                )

            reserved_change = quantity

        elif movement_type == "release":
            if quantity > reserved_before:
                db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail=(
                        "Cannot release more than the currently "
                        f"reserved quantity: {reserved_before}."
                    ),
                )

            reserved_change = -quantity

        quantity_after = quantity_before + quantity_change
        reserved_after = reserved_before + reserved_change

        try:
            inventory.quantity_on_hand = quantity_after
            inventory.reserved_quantity = reserved_after

            movement = InventoryMovementRepository.create(
                db,
                {
                    "inventory_id": inventory.id,
                    "movement_type": movement_type,
                    "quantity_change": quantity_change,
                    "reserved_change": reserved_change,
                    "quantity_before": quantity_before,
                    "quantity_after": quantity_after,
                    "reserved_before": reserved_before,
                    "reserved_after": reserved_after,
                    "reference_number": reference_number,
                    "notes": notes,
                },
            )

            db.commit()
            db.refresh(movement)

            return movement

        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Inventory movement violates a database constraint.",
            ) from exc

        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_movement_history(
        db: Session,
        inventory_id: int,
        skip: int = 0,
        limit: int = 50,
        movement_type: str | None = None,
        start_date=None,
        end_date=None,
    ):
        if skip < 0 or limit < 1 or limit > 100:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Invalid pagination parameters.",
            )

        allowed_types = (
            InventoryMovementService.MOVEMENT_TYPES | {"opening_balance"}
        )

        if movement_type is not None and movement_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Invalid movement type filter.",
            )

        for date_value in (start_date, end_date):
            if date_value is not None and (
                date_value.tzinfo is None
                or date_value.utcoffset() is None
            ):
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail="Date filters must include a timezone offset.",
                )

        if (
            start_date is not None
            and end_date is not None
            and start_date > end_date
        ):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="start_date cannot be later than end_date.",
            )

        inventory = InventoryRepository.get_by_id(db, inventory_id)

        if inventory is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory record not found.",
            )

        return InventoryMovementRepository.get_by_inventory(
            db,
            inventory_id,
            skip=skip,
            limit=limit,
            movement_type=movement_type,
            start_date=start_date,
            end_date=end_date,
        )
