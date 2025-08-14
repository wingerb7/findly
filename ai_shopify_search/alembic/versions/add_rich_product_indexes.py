"""add rich product indexes

Revision ID: rich_product_indexes_001
Revises: rich_product_attributes_001
Create Date: 2024-01-15 11:00:00.000000

"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision = "rich_product_indexes_001"
down_revision = "rich_product_attributes_001"
branch_labels = None
depends_on = None


def upgrade():
    # Add GIN indexes for JSONB columns
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_products_product_attributes ON products USING GIN (product_attributes)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_products_text_embedding ON products USING GIN (text_embedding)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_products_combined_embedding ON products USING GIN (combined_embedding)"
    )

    # Add B-tree indexes for frequently queried columns
    op.create_index("idx_products_vendor", "products", ["vendor"])
    op.create_index("idx_products_product_type", "products", ["product_type"])
    op.create_index("idx_products_stock_status", "products", ["stock_status"])
    op.create_index("idx_products_status", "products", ["status"])
    op.create_index("idx_products_sku", "products", ["sku"])
    op.create_index("idx_products_barcode", "products", ["barcode"])

    # Add composite indexes for common query patterns
    op.create_index("idx_products_vendor_type", "products", ["vendor", "product_type"])
    op.create_index("idx_products_status_stock", "products", ["status", "stock_status"])
    op.create_index("idx_products_price_status", "products", ["price", "status"])

    # Add partial indexes for active products
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_products_active ON products (price, vendor, product_type) WHERE status = 'active'"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_products_in_stock ON products (price, vendor, product_type) WHERE stock_status = 'in_stock'"
    )


def downgrade():
    # Drop GIN indexes
    op.execute("DROP INDEX IF EXISTS idx_products_product_attributes")
    op.execute("DROP INDEX IF EXISTS idx_products_text_embedding")
    op.execute("DROP INDEX IF EXISTS idx_products_combined_embedding")

    # Drop B-tree indexes
    op.drop_index("idx_products_vendor", table_name="products")
    op.drop_index("idx_products_product_type", table_name="products")
    op.drop_index("idx_products_stock_status", table_name="products")
    op.drop_index("idx_products_status", table_name="products")
    op.drop_index("idx_products_sku", table_name="products")
    op.drop_index("idx_products_barcode", table_name="products")

    # Drop composite indexes
    op.drop_index("idx_products_vendor_type", table_name="products")
    op.drop_index("idx_products_status_stock", table_name="products")
    op.drop_index("idx_products_price_status", table_name="products")

    # Drop partial indexes
    op.execute("DROP INDEX IF EXISTS idx_products_active")
    op.execute("DROP INDEX IF EXISTS idx_products_in_stock")
