"""add_image_embedding_column

Revision ID: 7e0e09f9c131
Revises: 5bdc8d5be458
Create Date: 2025-08-05 21:34:28.805989

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "7e0e09f9c131"
down_revision: Union[str, Sequence[str], None] = "5bdc8d5be458"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add image_embedding column to products table."""
    # Add image_embedding column to main products table
    op.add_column("products", sa.Column("image_embedding", sa.JSON(), nullable=True))


def downgrade() -> None:
    """Remove image_embedding column from products table."""
    # Remove image_embedding column from main products table
    op.drop_column("products", "image_embedding")
