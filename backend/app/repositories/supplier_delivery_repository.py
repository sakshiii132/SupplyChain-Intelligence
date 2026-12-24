from app.models.supplier_delivery import SupplierDelivery
from sqlalchemy import select
from sqlalchemy.orm import Session


class SupplierDeliveryRepository:
    @staticmethod
    def create(
        db: Session,
        supplier_id: int,
        delivery_data: dict,
    ) -> SupplierDelivery:
        delivery = SupplierDelivery(
            supplier_id=supplier_id,
            **delivery_data,
        )
        db.add(delivery)
        db.flush()
        db.refresh(delivery)
        return delivery

    @staticmethod
    def get_by_id(
        db: Session,
        delivery_id: int,
    ) -> SupplierDelivery | None:
        statement = select(SupplierDelivery).where(SupplierDelivery.id == delivery_id)
        return db.scalar(statement)

    @staticmethod
    def get_by_supplier(
        db: Session,
        supplier_id: int,
        skip: int = 0,
        limit: int = 50,
        delivery_status: str | None = None,
    ) -> list[SupplierDelivery]:
        statement = select(SupplierDelivery).where(SupplierDelivery.supplier_id == supplier_id)

        if delivery_status is not None:
            statement = statement.where(SupplierDelivery.status == delivery_status)

        statement = (
            statement.order_by(
                SupplierDelivery.order_date.desc(),
                SupplierDelivery.id.desc(),
            )
            .offset(skip)
            .limit(limit)
        )

        return list(db.scalars(statement).all())

    @staticmethod
    def update(
        db: Session,
        delivery: SupplierDelivery,
        update_data: dict,
    ) -> SupplierDelivery:
        for field, value in update_data.items():
            setattr(delivery, field, value)

        db.flush()
        db.refresh(delivery)
        return delivery

    @staticmethod
    def get_all_by_supplier(
        db: Session,
        supplier_id: int,
    ) -> list[SupplierDelivery]:
        statement = (
            select(SupplierDelivery)
            .where(SupplierDelivery.supplier_id == supplier_id)
            .order_by(
                SupplierDelivery.order_date.desc(),
                SupplierDelivery.id.desc(),
            )
        )
        return list(db.scalars(statement).all())


    @staticmethod
    def get_global_performance_summary(db: Session) -> dict:
        from sqlalchemy import case, func

        statement = select(
            func.count(SupplierDelivery.id),
            func.sum(
                case(
                    (
                        SupplierDelivery.actual_delivery_date
                        <= SupplierDelivery.expected_delivery_date,
                        1,
                    ),
                    else_=0,
                )
            ),
        ).where(
            SupplierDelivery.status == "delivered",
            SupplierDelivery.actual_delivery_date.is_not(None),
        )

        completed, on_time = db.execute(statement).one()
        completed = completed or 0
        on_time = on_time or 0
        late = completed - on_time

        return {
            "completed_deliveries": completed,
            "on_time_deliveries": on_time,
            "late_deliveries": late,
            "on_time_delivery_rate": (
                round(on_time / completed * 100, 2)
                if completed
                else None
            ),
        }
