from app.models.supplier import Supplier
from app.schemas.supplier import SupplierCreate, SupplierUpdate
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session


class SupplierRepository:
    @staticmethod
    def create(db: Session, supplier_data: SupplierCreate) -> Supplier:
        supplier = Supplier(**supplier_data.model_dump())
        db.add(supplier)
        db.flush()
        db.refresh(supplier)
        return supplier

    @staticmethod
    def get_by_id(db: Session, supplier_id: int) -> Supplier | None:
        statement = select(Supplier).where(Supplier.id == supplier_id)
        return db.scalar(statement)

    @staticmethod
    def get_by_code(db: Session, code: str) -> Supplier | None:
        statement = select(Supplier).where(Supplier.code == code)
        return db.scalar(statement)

    @staticmethod
    def _filter_conditions(search: str | None, is_active: bool | None):
        conditions = []

        if search and search.strip():
            pattern = f"%{search.strip()}%"
            conditions.append(
                or_(
                    Supplier.name.ilike(pattern),
                    Supplier.code.ilike(pattern),
                    Supplier.country.ilike(pattern),
                )
            )

        if is_active is not None:
            conditions.append(Supplier.is_active.is_(is_active))

        return conditions

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 50,
        search: str | None = None,
        is_active: bool | None = None,
    ) -> list[Supplier]:
        conditions = SupplierRepository._filter_conditions(search, is_active)

        statement = (
            select(Supplier)
            .where(*conditions)
            .order_by(Supplier.id)
            .offset(skip)
            .limit(limit)
        )

        return list(db.scalars(statement).all())

    @staticmethod
    def count_all(
        db: Session,
        search: str | None = None,
        is_active: bool | None = None,
    ) -> int:
        conditions = SupplierRepository._filter_conditions(search, is_active)

        statement = (
            select(func.count())
            .select_from(Supplier)
            .where(*conditions)
        )

        return db.scalar(statement) or 0

    @staticmethod
    def get_metrics_summary(db: Session) -> dict:
        statement = select(
            func.count(Supplier.reliability_score),
            func.avg(Supplier.reliability_score),
            func.count(Supplier.lead_time_days),
            func.avg(Supplier.lead_time_days),
        )

        result = db.execute(statement).one()
        reliability_count, average_reliability, lead_time_count, average_lead_time = result

        return {
            "average_reliability": (
                round(float(average_reliability), 2)
                if average_reliability is not None
                else None
            ),
            "reliability_supplier_count": reliability_count,
            "average_lead_time_days": (
                round(float(average_lead_time), 2)
                if average_lead_time is not None
                else None
            ),
            "lead_time_supplier_count": lead_time_count,
        }

    @staticmethod
    def count_active(db: Session) -> int:
        statement = (
            select(func.count())
            .select_from(Supplier)
            .where(Supplier.is_active.is_(True))
        )
        return db.scalar(statement) or 0

    @staticmethod
    def update(
        db: Session,
        supplier: Supplier,
        supplier_data: SupplierUpdate,
    ) -> Supplier:
        update_data = supplier_data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(supplier, field, value)

        db.flush()
        db.refresh(supplier)
        return supplier

    @staticmethod
    def delete(db: Session, supplier: Supplier) -> None:
        db.delete(supplier)
        db.flush()
