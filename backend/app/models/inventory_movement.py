from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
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

if TYPE_CHECKING:
    from app.models.inventory import Inventory



class InventoryMovement(Base):
    __tablename__ = "inventory_movements"

    __table_args__ = (
        CheckConstraint(
            "quantity_before >= 0 AND quantity_after >= 0",
            name="ck_movement_quantity_nonnegative",
        ),
        CheckConstraint(
            "reserved_before >= 0 AND reserved_after >= 0",
            name="ck_movement_reserved_nonnegative",
        ),
        CheckConstraint(
            "reserved_before <= quantity_before "
            "AND reserved_after <= quantity_after",
            name="ck_movement_reserved_lte_quantity",
        ),
        CheckConstraint(
            "quantity_after = quantity_before + quantity_change",
            name="ck_movement_quantity_balance",
        ),
        CheckConstraint(
            "reserved_after = reserved_before + reserved_change",
            name="ck_movement_reserved_balance",
        ),
        CheckConstraint(
            "movement_type IN ("
            "'opening_balance', 'stock_in', 'stock_out', "
            "'adjustment_in', 'adjustment_out', 'reserve', 'release'"
            ")",
            name="ck_movement_type_valid",
        ),
        Index("ix_inventory_movements_inventory_id", "inventory_id"),
        Index(
            "ix_inventory_movements_created_at",
            "created_at",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    inventory_id: Mapped[int] = mapped_column(
        ForeignKey("inventory.id", ondelete="RESTRICT"),
        nullable=False,
    )

    movement_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    quantity_change: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    reserved_change: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    quantity_before: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    quantity_after: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    reserved_before: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    reserved_after: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    reference_number: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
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

    inventory: Mapped[Inventory] = relationship(
        back_populates="movements",
    )
