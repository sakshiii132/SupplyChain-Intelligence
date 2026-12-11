from app.models.warehouse import Warehouse
from app.schemas.warehouse import WarehouseCreate, WarehouseUpdate
from sqlalchemy import select
from sqlalchemy.orm import Session


class WarehouseRepository:

    @staticmethod
    def create(db: Session, warehouse_data: WarehouseCreate) -> Warehouse:
        warehouse = Warehouse(**warehouse_data.model_dump())
        db.add(warehouse)
        db.flush()
        db.refresh(warehouse)
        return warehouse

    @staticmethod
    def get_by_id(db: Session, warehouse_id: int) -> Warehouse | None:
        return db.scalar(select(Warehouse).where(Warehouse.id == warehouse_id))

    @staticmethod
    def get_by_code(db: Session, code: str) -> Warehouse | None:
        return db.scalar(select(Warehouse).where(Warehouse.code == code))

    @staticmethod
    def get_all(
        db: Session, skip: int = 0, limit: int = 50
    ) -> list[Warehouse]:
        statement = (
            select(Warehouse)
            .order_by(Warehouse.id)
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())

    @staticmethod
    def update(
        db: Session, warehouse: Warehouse, warehouse_data: WarehouseUpdate
    ) -> Warehouse:
        for field, value in warehouse_data.model_dump(exclude_unset=True).items():
            setattr(warehouse, field, value)

        db.flush()
        db.refresh(warehouse)
        return warehouse

    @staticmethod
    def deactivate(db: Session, warehouse: Warehouse) -> Warehouse:
        warehouse.is_active = False
        db.flush()
        db.refresh(warehouse)
        return warehouse
