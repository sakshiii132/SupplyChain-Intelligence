from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class SupplierDelivery(Base):
    __tablename__ = "supplier_deliveries"

    __table_args__ = (
        Index("ix_supplier_deliveries_supplier_id", "supplier_id"),
        Index(
            "ix_supplier_deliveries_expected_delivery_date",
            "expected_delivery_date",
        ),
        Index("ix_supplier_deliveries_status", "status"),
        CheckConstraint(
            "quantity_ordered > 0",
            name="ck_supplier_delivery_ordered_positive",
        ),
        CheckConstraint(
            "quantity_received >= 0 AND quantity_received <= quantity_ordered",
            name="ck_supplier_delivery_received_valid",
        ),
        CheckConstraint(
            "expected_delivery_date >= order_date",
            name="ck_supplier_delivery_expected_date_valid",
        ),
        CheckConstraint(
            "status IN ('pending', 'partially_received', 'delivered', 'cancelled')",
            name="ck_supplier_delivery_status_valid",
        ),
        CheckConstraint(
            "(status != 'delivered' OR actual_delivery_date IS NOT NULL)",
            name="ck_supplier_delivery_delivered_date_required",
        ),
        CheckConstraint(
            "(status != 'delivered' OR quantity_received = quantity_ordered)",
            name="ck_supplier_delivery_delivered_quantity_complete",
        ),
        CheckConstraint(
            "(status != 'partially_received' OR "
            "(quantity_received > 0 AND quantity_received < quantity_ordered))",
            name="ck_supplier_delivery_partial_quantity_valid",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    supplier_id: Mapped[int] = mapped_column(
        ForeignKey("suppliers.id", ondelete="RESTRICT"),
        nullable=False,
    )

    purchase_order_number: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    order_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    expected_delivery_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    actual_delivery_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    quantity_ordered: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    quantity_received: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="pending",
        server_default="pending",
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    supplier = relationship("Supplier", back_populates="deliveries")
