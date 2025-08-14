"""add rich product attributes and embeddings

Revision ID: rich_product_attributes_001
Revises: 5bdc8d5be458
Create Date: 2024-01-15 10:00:00.000000

"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision = "rich_product_attributes_001"
down_revision = "5bdc8d5be458"
branch_labels = None
depends_on = None


def upgrade():
    # Add new columns to products table
    op.add_column("products", sa.Column("description", sa.Text(), nullable=True))
    op.add_column("products", sa.Column("vendor", sa.String(), nullable=True))
    op.add_column("products", sa.Column("product_type", sa.String(), nullable=True))
    op.add_column("products", sa.Column("seo_title", sa.String(), nullable=True))
    op.add_column("products", sa.Column("seo_description", sa.Text(), nullable=True))
    op.add_column(
        "products",
        sa.Column(
            "product_attributes", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
    )
    op.add_column("products", sa.Column("stock_status", sa.String(), nullable=True))
    op.add_column("products", sa.Column("sku", sa.String(), nullable=True))
    op.add_column("products", sa.Column("barcode", sa.String(), nullable=True))
    op.add_column("products", sa.Column("status", sa.String(), nullable=True))
    op.add_column(
        "products",
        sa.Column(
            "text_embedding", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
    )
    op.add_column(
        "products",
        sa.Column(
            "combined_embedding", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
    )


def downgrade():
    # Remove new columns from products table
    op.drop_column("products", "combined_embedding")
    op.drop_column("products", "text_embedding")
    op.drop_column("products", "status")
    op.drop_column("products", "barcode")
    op.drop_column("products", "sku")
    op.drop_column("products", "stock_status")
    op.drop_column("products", "product_attributes")
    op.drop_column("products", "seo_description")
    op.drop_column("products", "seo_title")
    op.drop_column("products", "product_type")
    op.drop_column("products", "vendor")
    op.drop_column("products", "description")
