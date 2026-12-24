"""add account approval status

Revision ID: a71c4e8f2b90
Revises: 9d5cc0355187
Create Date: 2026-12-20
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a71c4e8f2b90"
down_revision: str | Sequence[str] | None = "9d5cc0355187"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "approval_status",
            sa.String(length=20),
            nullable=False,
            server_default="approved",
        ),
    )
    op.add_column(
        "users",
        sa.Column(
            "requested_role",
            sa.String(length=20),
            nullable=False,
            server_default="analyst",
        ),
    )
    op.execute("UPDATE users SET requested_role = role")

    op.add_column(
        "users",
        sa.Column(
            "is_super_admin",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )
    op.execute(
        """
        UPDATE users
        SET is_super_admin = TRUE
        WHERE id = (
            SELECT MIN(id)
            FROM users
            WHERE role = 'admin' AND is_active = TRUE
        )
        """
    )


def downgrade() -> None:
    op.drop_column("users", "is_super_admin")
    op.drop_column("users", "requested_role")
    op.drop_column("users", "approval_status")
