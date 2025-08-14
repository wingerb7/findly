"""Fix products schema with proper PostgreSQL types

Revision ID: fix_products_schema
Revises: d231547a61f4
Create Date: 2025-08-04 10:00:00.000000

"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision = "fix_products_schema"
down_revision = "d231547a61f4"
branch_labels = None
depends_on = None


def upgrade():
    """Upgrade database schema."""
    # Drop existing products table to avoid data type conflicts
    op.execute("DROP TABLE IF EXISTS products CASCADE")

    # Create products table with correct schema
    op.create_table(
        "products",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("shopify_id", sa.String(), nullable=True),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("tags", postgresql.JSONB(), nullable=True),
        sa.Column("price", sa.Float(), nullable=True),
        sa.Column("embedding", postgresql.JSONB(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(), server_default=sa.func.now(), nullable=True
        ),
        sa.Column(
            "updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=True
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create indexes
    op.create_index(op.f("ix_products_id"), "products", ["id"], unique=False)
    op.create_index(
        op.f("ix_products_shopify_id"), "products", ["shopify_id"], unique=True
    )

    # Create GIN index for JSONB columns
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_products_tags ON products USING GIN (tags)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_products_embedding ON products USING GIN (embedding)"
    )


def downgrade():
    """Downgrade database schema."""
    # Drop the products table
    op.drop_index(op.f("ix_products_shopify_id"), table_name="products")
    op.drop_index(op.f("ix_products_id"), table_name="products")
    op.drop_table("products")
