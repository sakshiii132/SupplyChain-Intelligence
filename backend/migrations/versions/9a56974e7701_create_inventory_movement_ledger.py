"""Create inventory movement ledger with opening balance history."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "9a56974e7701"
down_revision: str | Sequence[str] | None = "8a4c2f7b1d90"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "inventory_movements",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("inventory_id", sa.Integer(), nullable=False),
        sa.Column("movement_type", sa.String(length=30), nullable=False),
        sa.Column("quantity_change", sa.Integer(), nullable=False),
        sa.Column("reserved_change", sa.Integer(), nullable=False),
        sa.Column("quantity_before", sa.Integer(), nullable=False),
        sa.Column("quantity_after", sa.Integer(), nullable=False),
        sa.Column("reserved_before", sa.Integer(), nullable=False),
        sa.Column("reserved_after", sa.Integer(), nullable=False),
        sa.Column("reference_number", sa.String(length=100), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "movement_type IN ('opening_balance', 'stock_in', 'stock_out', "
            "'adjustment_in', 'adjustment_out', 'reserve', 'release')",
            name="ck_movement_type_valid",
        ),
        sa.CheckConstraint(
            "quantity_after = quantity_before + quantity_change",
            name="ck_movement_quantity_balance",
        ),
        sa.CheckConstraint(
            "quantity_before >= 0 AND quantity_after >= 0",
            name="ck_movement_quantity_nonnegative",
        ),
        sa.CheckConstraint(
            "reserved_after = reserved_before + reserved_change",
            name="ck_movement_reserved_balance",
        ),
        sa.CheckConstraint(
            "reserved_before <= quantity_before "
            "AND reserved_after <= quantity_after",
            name="ck_movement_reserved_lte_quantity",
        ),
        sa.CheckConstraint(
            "reserved_before >= 0 AND reserved_after >= 0",
            name="ck_movement_reserved_nonnegative",
        ),
        sa.ForeignKeyConstraint(
            ["inventory_id"],
            ["inventory.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_inventory_movements_created_at",
        "inventory_movements",
        ["created_at"],
        unique=False,
    )

    op.create_index(
        "ix_inventory_movements_inventory_id",
        "inventory_movements",
        ["inventory_id"],
        unique=False,
    )

    # Preserve the existing inventory state as its opening balance.
    op.execute(
        sa.text(
            """
            INSERT INTO inventory_movements (
                inventory_id,
                movement_type,
                quantity_change,
                reserved_change,
                quantity_before,
                quantity_after,
                reserved_before,
                reserved_after,
                reference_number,
                notes
            )
            SELECT
                id,
                'opening_balance',
                quantity_on_hand,
                reserved_quantity,
                0,
                quantity_on_hand,
                0,
                reserved_quantity,
                'MIGRATION-OPENING-BALANCE',
                'Opening balance captured during inventory movement migration.'
            FROM inventory
            ORDER BY id
            """
        )
    )


def downgrade() -> None:
    op.drop_index(
        "ix_inventory_movements_inventory_id",
        table_name="inventory_movements",
    )
    op.drop_index(
        "ix_inventory_movements_created_at",
        table_name="inventory_movements",
    )
    op.drop_table("inventory_movements")
