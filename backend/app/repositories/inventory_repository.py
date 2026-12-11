
from app.models.inventory import Inventory
from app.schemas.inventory import InventoryCreate, InventoryUpdate
from sqlalchemy import select
from sqlalchemy.orm import Session


class InventoryRepository:

    @staticmethod
    def create(db: Session, inventory_data: InventoryCreate) -> Inventory:
        inventory = Inventory(**inventory_data.model_dump())
        db.add(inventory)
        db.flush()
        db.refresh(inventory)
        return inventory

    @staticmethod
    def get_by_id(db: Session, inventory_id: int) -> Inventory | None:
        statement = select(Inventory).where(Inventory.id == inventory_id)
        return db.scalar(statement)

    @staticmethod
    def get_by_product_and_warehouse(
        db: Session,
        product_id: int,
        warehouse_id: int,
    ) -> Inventory | None:
        statement = select(Inventory).where(
            Inventory.product_id == product_id,
            Inventory.warehouse_id == warehouse_id,
        )
        return db.scalar(statement)

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Inventory]:
        statement = (
            select(Inventory)
            .order_by(Inventory.id)
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())

    @staticmethod
    def get_by_warehouse(
        db: Session,
        warehouse_id: int,
    ) -> list[Inventory]:
        statement = (
            select(Inventory)
            .where(Inventory.warehouse_id == warehouse_id)
            .order_by(Inventory.id)
        )
        return list(db.scalars(statement).all())

    @staticmethod
    def update(
        db: Session,
        inventory: Inventory,
        inventory_data: InventoryUpdate,
    ) -> Inventory:
        update_data = inventory_data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(inventory, field, value)

        db.flush()
        db.refresh(inventory)
        return inventory

    @staticmethod
    def delete(db: Session, inventory: Inventory) -> None:
        db.delete(inventory)
        db.flush()
