from datetime import datetime

from app.models.inventory import Inventory
from app.models.inventory_movement import InventoryMovement
from sqlalchemy import select
from sqlalchemy.orm import Session


class InventoryMovementRepository:

    @staticmethod
    def get_inventory_for_update(
        db: Session,
        inventory_id: int,
    ) -> Inventory | None:
        statement = (
            select(Inventory)
            .where(Inventory.id == inventory_id)
            .with_for_update()
        )
        return db.scalar(statement)

    @staticmethod
    def create(
        db: Session,
        movement_data: dict,
    ) -> InventoryMovement:
        movement = InventoryMovement(**movement_data)
        db.add(movement)
        db.flush()
        db.refresh(movement)
        return movement

    @staticmethod
    def get_by_inventory(
        db: Session,
        inventory_id: int,
        skip: int = 0,
        limit: int = 50,
        movement_type: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[InventoryMovement]:

        statement = select(InventoryMovement).where(
            InventoryMovement.inventory_id == inventory_id
        )

        if movement_type is not None:
            statement = statement.where(
                InventoryMovement.movement_type == movement_type
            )

        if start_date is not None:
            statement = statement.where(
                InventoryMovement.created_at >= start_date
            )

        if end_date is not None:
            statement = statement.where(
                InventoryMovement.created_at <= end_date
            )

        statement = (
            statement
            .order_by(
                InventoryMovement.created_at.desc(),
                InventoryMovement.id.desc(),
            )
            .offset(skip)
            .limit(limit)
        )

        return list(db.scalars(statement).all())
