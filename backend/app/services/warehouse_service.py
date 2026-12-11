from app.repositories.warehouse_repository import WarehouseRepository
from app.schemas.warehouse import WarehouseCreate, WarehouseUpdate
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


class WarehouseService:

    @staticmethod
    def create_warehouse(db: Session, warehouse_data: WarehouseCreate):
        existing = WarehouseRepository.get_by_code(db, warehouse_data.code)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A warehouse with this code already exists.",
            )

        try:
            warehouse = WarehouseRepository.create(db, warehouse_data)
            db.commit()
            db.refresh(warehouse)
            return warehouse
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Warehouse code already exists or violates a database constraint.",
            ) from exc

    @staticmethod
    def get_warehouse(db: Session, warehouse_id: int):
        warehouse = WarehouseRepository.get_by_id(db, warehouse_id)
        if warehouse is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Warehouse not found.",
            )
        return warehouse

    @staticmethod
    def get_warehouses(db: Session, skip: int = 0, limit: int = 50):
        if skip < 0 or limit < 1 or limit > 100:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid pagination parameters.",
            )
        return WarehouseRepository.get_all(db, skip, limit)

    @staticmethod
    def update_warehouse(
        db: Session, warehouse_id: int, warehouse_data: WarehouseUpdate
    ):
        warehouse = WarehouseService.get_warehouse(db, warehouse_id)
        update_data = warehouse_data.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Provide at least one field to update.",
            )

        new_code = update_data.get("code")
        if new_code and new_code != warehouse.code:
            existing = WarehouseRepository.get_by_code(db, new_code)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Another warehouse already uses this code.",
                )

        try:
            updated_warehouse = WarehouseRepository.update(
                db, warehouse, warehouse_data
            )
            db.commit()
            db.refresh(updated_warehouse)
            return updated_warehouse
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Warehouse update violates a database constraint.",
            ) from exc

    @staticmethod
    def delete_warehouse(db: Session, warehouse_id: int):
        warehouse = WarehouseService.get_warehouse(db, warehouse_id)

        if not warehouse.is_active:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Warehouse is already inactive.",
            )

        try:
            WarehouseRepository.deactivate(db, warehouse)
            db.commit()
        except Exception:
            db.rollback()
            raise

        return {"message": "Warehouse deactivated successfully."}
