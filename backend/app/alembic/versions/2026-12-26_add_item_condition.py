"""Add Item Condition

Revision ID: 2259cb6d3ef9
Revises: 7d42092ce8b9
Create Date: 2026-12-26 18:30:36.019554
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "2259cb6d3ef9"
down_revision: str | Sequence[str] | None = "7d42092ce8b9"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Apply this revision's changes to the database."""
    # Every price so far is new. The default only fills existing rows, so new
    # rows must say their condition.
    op.add_column(
        "pricehistory",
        sa.Column(
            "condition", sa.String(length=255), nullable=False, server_default="New"
        ),
    )
    op.alter_column("pricehistory", "condition", server_default=None)


def downgrade() -> None:
    """Undo this revision's changes to the database."""
    op.drop_column("pricehistory", "condition")
