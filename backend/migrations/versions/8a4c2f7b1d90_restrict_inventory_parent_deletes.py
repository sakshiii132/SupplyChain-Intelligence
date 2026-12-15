"""Restrict deletion of products and warehouses referenced by inventory."""

from alembic import op

revision = "8a4c2f7b1d90"
down_revision = "dc950ad44ed4"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint(
        "inventory_product_id_fkey",
        "inventory",
        type_="foreignkey",
    )

    op.drop_constraint(
        "inventory_warehouse_id_fkey",
        "inventory",
        type_="foreignkey",
    )

    op.create_foreign_key(
        "fk_inventory_product_id_products",
        "inventory",
        "products",
        ["product_id"],
        ["id"],
        ondelete="RESTRICT",
    )

    op.create_foreign_key(
        "fk_inventory_warehouse_id_warehouses",
        "inventory",
        "warehouses",
        ["warehouse_id"],
        ["id"],
        ondelete="RESTRICT",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_inventory_product_id_products",
        "inventory",
        type_="foreignkey",
    )

    op.drop_constraint(
        "fk_inventory_warehouse_id_warehouses",
        "inventory",
        type_="foreignkey",
    )

    op.create_foreign_key(
        "inventory_product_id_fkey",
        "inventory",
        "products",
        ["product_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.create_foreign_key(
        "inventory_warehouse_id_fkey",
        "inventory",
        "warehouses",
        ["warehouse_id"],
        ["id"],
        ondelete="CASCADE",
    )
