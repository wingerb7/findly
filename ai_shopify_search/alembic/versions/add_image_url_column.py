"""add image_url column

Revision ID: add_image_url_001
Revises: rich_product_attributes_001
Create Date: 2024-01-15 11:00:00.000000

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision = "add_image_url_001"
down_revision = "rich_product_attributes_001"
branch_labels = None
depends_on = None


def upgrade():
    # Add image_url column to products table
    op.add_column("products", sa.Column("image_url", sa.String(), nullable=True))


def downgrade():
    # Remove image_url column from products table
    op.drop_column("products", "image_url")
