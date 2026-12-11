from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate
from sqlalchemy import select
from sqlalchemy.orm import Session


class ProductRepository:

    @staticmethod
    def create(db: Session, product_data: ProductCreate) -> Product:
        product = Product(**product_data.model_dump())
        db.add(product)
        db.flush()
        db.refresh(product)
        return product

    @staticmethod
    def get_by_id(db: Session, product_id: int) -> Product | None:
        return db.scalar(select(Product).where(Product.id == product_id))

    @staticmethod
    def get_by_sku(db: Session, sku: str) -> Product | None:
        return db.scalar(select(Product).where(Product.sku == sku))

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 50) -> list[Product]:
        statement = (
            select(Product)
            .order_by(Product.id)
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())

    @staticmethod
    def update(
        db: Session, product: Product, product_data: ProductUpdate
    ) -> Product:
        for field, value in product_data.model_dump(exclude_unset=True).items():
            setattr(product, field, value)

        db.flush()
        db.refresh(product)
        return product

    @staticmethod
    def deactivate(db: Session, product: Product) -> Product:
        product.is_active = False
        db.flush()
        db.refresh(product)
        return product
