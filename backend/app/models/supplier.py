
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Index,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    __table_args__ = (
        Index("ix_suppliers_code", "code", unique=True),
        Index("ix_suppliers_name", "name"),
        CheckConstraint(
            "lead_time_days IS NULL OR lead_time_days >= 0",
            name="ck_suppliers_lead_time_nonnegative",
        ),
        CheckConstraint(
            "reliability_score IS NULL OR "
            "(reliability_score >= 0 AND reliability_score <= 100)",
            name="ck_suppliers_reliability_score_range",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    code: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    contact_email: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    contact_phone: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )
    country: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    lead_time_days: Mapped[int | None] = mapped_column(
        nullable=True
    )

    reliability_score: Mapped[float | None] = mapped_column(
        Numeric(5, 2), nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    deliveries = relationship("SupplierDelivery", back_populates="supplier")

