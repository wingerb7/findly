"""Add created_at and updated_at to products

Revision ID: 90db62ad7e85
Revises:
Create Date: 2025-08-03 21:27:56.954872

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "90db62ad7e85"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Add created_at and updated_at columns to products table
    op.add_column(
        "products",
        sa.Column(
            "created_at", sa.TIMESTAMP(), server_default=sa.func.now(), nullable=True
        ),
    )
    op.add_column(
        "products",
        sa.Column(
            "updated_at", sa.TIMESTAMP(), server_default=sa.func.now(), nullable=True
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    # Remove created_at and updated_at columns from products table
    op.drop_column("products", "updated_at")
    op.drop_column("products", "created_at")
