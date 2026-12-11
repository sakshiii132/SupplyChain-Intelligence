
from app.repositories.supplier_repository import SupplierRepository
from app.schemas.supplier import SupplierCreate, SupplierUpdate
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


class SupplierService:

    @staticmethod
    def create_supplier(db: Session, supplier_data: SupplierCreate):
        existing = SupplierRepository.get_by_code(db, supplier_data.code)

        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A supplier with this code already exists.",
            )

        try:
            supplier = SupplierRepository.create(db, supplier_data)
            db.commit()
            db.refresh(supplier)
            return supplier
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Supplier code already exists or violates a database constraint.",
            ) from exc

    @staticmethod
    def get_supplier(db: Session, supplier_id: int):
        supplier = SupplierRepository.get_by_id(db, supplier_id)

        if supplier is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Supplier not found.",
            )

        return supplier

    @staticmethod
    def get_suppliers(
        db: Session,
        skip: int = 0,
        limit: int = 50,
    ):
        if skip < 0 or limit < 1 or limit > 100:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid pagination parameters.",
            )

        return SupplierRepository.get_all(db, skip, limit)

    @staticmethod
    def update_supplier(
        db: Session,
        supplier_id: int,
        supplier_data: SupplierUpdate,
    ):
        supplier = SupplierService.get_supplier(db, supplier_id)
        update_data = supplier_data.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Provide at least one field to update.",
            )

        new_code = update_data.get("code")

        if new_code and new_code != supplier.code:
            existing = SupplierRepository.get_by_code(db, new_code)

            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Another supplier already uses this code.",
                )

        try:
            updated_supplier = SupplierRepository.update(
                db, supplier, supplier_data
            )
            db.commit()
            db.refresh(updated_supplier)
            return updated_supplier
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Supplier update violates a database constraint.",
            ) from exc

    @staticmethod
    def delete_supplier(db: Session, supplier_id: int):
        supplier = SupplierService.get_supplier(db, supplier_id)

        try:
            SupplierRepository.delete(db, supplier)
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Supplier cannot be deleted because it is referenced by other records.",
            ) from exc

        return {"message": "Supplier deleted successfully."}
