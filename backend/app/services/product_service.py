from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


class ProductService:

    @staticmethod
    def create_product(db: Session, product_data: ProductCreate):
        existing = ProductRepository.get_by_sku(db, product_data.sku)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A product with this SKU already exists.",
            )

        try:
            product = ProductRepository.create(db, product_data)
            db.commit()
            db.refresh(product)
            return product
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Product SKU already exists or violates a database constraint.",
            ) from exc

    @staticmethod
    def get_product(db: Session, product_id: int):
        product = ProductRepository.get_by_id(db, product_id)
        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found.",
            )
        return product

    @staticmethod
    def get_products(db: Session, skip: int = 0, limit: int = 50):
        if skip < 0 or limit < 1 or limit > 100:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid pagination parameters.",
            )
        return ProductRepository.get_all(db, skip, limit)

    @staticmethod
    def update_product(
        db: Session, product_id: int, product_data: ProductUpdate
    ):
        product = ProductService.get_product(db, product_id)
        update_data = product_data.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Provide at least one field to update.",
            )

        new_sku = update_data.get("sku")
        if new_sku and new_sku != product.sku:
            existing = ProductRepository.get_by_sku(db, new_sku)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Another product already uses this SKU.",
                )

        try:
            updated_product = ProductRepository.update(
                db, product, product_data
            )
            db.commit()
            db.refresh(updated_product)
            return updated_product
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Product update violates a database constraint.",
            ) from exc

    @staticmethod
    def delete_product(db: Session, product_id: int):
        product = ProductService.get_product(db, product_id)

        if not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Product is already inactive.",
            )

        try:
            ProductRepository.deactivate(db, product)
            db.commit()
        except Exception:
            db.rollback()
            raise

        return {"message": "Product deactivated successfully."}
