"""add combined_embedding_vector column

Revision ID: add_combined_embedding_vector_column
Revises: add_combined_embedding_vector
Create Date: 2025-01-06 19:30:00.000000

"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision = "add_combined_embedding_vector_column"
down_revision = "add_combined_embedding_vector"
branch_labels = None
depends_on = None


def upgrade():
    """Add combined_embedding_vector column to products table."""

    # Add combined_embedding_vector column
    op.execute(
        """
        ALTER TABLE products 
        ADD COLUMN combined_embedding_vector vector(1536)
    """
    )

    # Create index on the vector column for similarity search
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_products_combined_embedding_vector 
        ON products 
        USING ivfflat (combined_embedding_vector vector_cosine_ops)
        WITH (lists = 100)
    """
    )


def downgrade():
    """Remove combined_embedding_vector column."""

    # Drop the index first
    op.execute("DROP INDEX IF EXISTS idx_products_combined_embedding_vector")

    # Drop the column
    op.execute("ALTER TABLE products DROP COLUMN IF EXISTS combined_embedding_vector")
