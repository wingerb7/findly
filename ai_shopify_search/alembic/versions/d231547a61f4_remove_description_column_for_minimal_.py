"""Remove description column for minimal product storage

Revision ID: d231547a61f4
Revises: 90db62ad7e85
Create Date: 2025-08-04 09:43:30.168762

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d231547a61f4"
down_revision: Union[str, Sequence[str], None] = "90db62ad7e85"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema - Remove description column for minimal product storage."""
    # Remove description column from products table
    # This aligns with our privacy-focused approach: only store essential data
    op.drop_column("products", "description")


def downgrade() -> None:
    """Downgrade schema - Add back description column."""
    # Add description column back (nullable for existing data)
    op.add_column("products", sa.Column("description", sa.Text(), nullable=True))
