"""add_missing_product_columns

Revision ID: 98452a6005c7
Revises: 62e581773e54
Create Date: 2025-01-15 10:00:00.000000

"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision = "98452a6005c7"
down_revision = "62e581773e54"
branch_labels = None
depends_on = None


def upgrade():
    """Add missing product columns for rich product model."""

    # Add all missing columns that are referenced in the Product model
    columns_to_add = [
        ("description", sa.Text(), True),
        ("vendor", sa.String(), True),
        ("product_type", sa.String(), True),
        ("seo_title", sa.String(), True),
        ("seo_description", sa.Text(), True),
        ("product_attributes", postgresql.JSONB(astext_type=sa.Text()), True),
        ("stock_status", sa.String(), True),
        ("sku", sa.String(), True),
        ("barcode", sa.String(), True),
        ("status", sa.String(), True),
        ("image_embedding", postgresql.JSONB(astext_type=sa.Text()), True),
        ("text_embedding", postgresql.JSONB(astext_type=sa.Text()), True),
        ("combined_embedding", postgresql.JSONB(astext_type=sa.Text()), True),
    ]

    for column_name, column_type, nullable in columns_to_add:
        try:
            # Check if column already exists
            connection = op.get_bind()
            inspector = sa.inspect(connection)
            existing_columns = [
                col["name"] for col in inspector.get_columns("products")
            ]

            if column_name not in existing_columns:
                op.add_column(
                    "products", sa.Column(column_name, column_type, nullable=nullable)
                )
                print(f"✅ Added column: {column_name}")
            else:
                print(f"⚠️  Column already exists: {column_name}")
        except Exception as e:
            print(f"❌ Error adding column {column_name}: {e}")
            # Continue with other columns even if one fails


def downgrade():
    """Remove added product columns."""

    columns_to_remove = [
        "combined_embedding",
        "text_embedding",
        "image_embedding",
        "status",
        "barcode",
        "sku",
        "stock_status",
        "product_attributes",
        "seo_description",
        "seo_title",
        "product_type",
        "vendor",
        "description",
    ]

    for column_name in columns_to_remove:
        try:
            op.drop_column("products", column_name)
            print(f"✅ Removed column: {column_name}")
        except Exception as e:
            print(f"⚠️  Error removing column {column_name}: {e}")
            # Continue with other columns even if one fails
