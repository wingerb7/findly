"""add multi store support

Revision ID: add_multi_store_support
Revises: fix_products_schema
Create Date: 2025-08-05 10:00:00.000000

"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision = "add_multi_store_support"
down_revision = "fix_products_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create store_registry table
    op.create_table(
        "store_registry",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("store_id", sa.String(), nullable=False),
        sa.Column("store_name", sa.String(), nullable=False),
        sa.Column("shopify_domain", sa.String(), nullable=True),
        sa.Column("shopify_access_token", sa.String(), nullable=True),
        sa.Column("shopify_webhook_secret", sa.String(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        sa.Column("store_type", sa.String(), nullable=True),
        sa.Column("plan_type", sa.String(), nullable=True),
        sa.Column("database_url", sa.String(), nullable=True),
        sa.Column("redis_prefix", sa.String(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=True
        ),
        sa.Column(
            "updated_at", sa.DateTime(), server_default=sa.text("now()"), nullable=True
        ),
        sa.Column("last_sync_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_store_registry_store_id"), "store_registry", ["store_id"], unique=True
    )
    op.create_index(
        op.f("ix_store_registry_id"), "store_registry", ["id"], unique=False
    )

    # Create store_settings table
    op.create_table(
        "store_settings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("store_id", sa.String(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("logo_url", sa.String(), nullable=True),
        sa.Column("primary_color", sa.String(), nullable=True),
        sa.Column(
            "style_preferences", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.Column(
            "price_range", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.Column("tone_of_voice", sa.String(), nullable=True),
        sa.Column("default_search_limit", sa.Integer(), nullable=True),
        sa.Column("enable_fuzzy_search", sa.Boolean(), nullable=True),
        sa.Column("enable_ai_search", sa.Boolean(), nullable=True),
        sa.Column("enable_refinements", sa.Boolean(), nullable=True),
        sa.Column("enable_autocomplete", sa.Boolean(), nullable=True),
        sa.Column(
            "refinement_templates",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=True,
        ),
        sa.Column(
            "category_mappings", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.Column(
            "brand_priorities", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.Column(
            "color_preferences", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=True
        ),
        sa.Column(
            "updated_at", sa.DateTime(), server_default=sa.text("now()"), nullable=True
        ),
        sa.ForeignKeyConstraint(
            ["store_id"],
            ["store_registry.store_id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_store_settings_store_id"), "store_settings", ["store_id"], unique=True
    )
    op.create_index(
        op.f("ix_store_settings_id"), "store_settings", ["id"], unique=False
    )

    # Add store_id column to products table
    op.add_column("products", sa.Column("store_id", sa.String(), nullable=True))
    op.create_index(
        op.f("ix_products_store_id"), "products", ["store_id"], unique=False
    )

    # Add store_id column to search_analytics table
    op.add_column("search_analytics", sa.Column("store_id", sa.String(), nullable=True))
    op.create_index(
        op.f("ix_search_analytics_store_id"),
        "search_analytics",
        ["store_id"],
        unique=False,
    )

    # Add store_id column to query_suggestions table
    op.add_column(
        "query_suggestions", sa.Column("store_id", sa.String(), nullable=True)
    )
    op.create_index(
        op.f("ix_query_suggestions_store_id"),
        "query_suggestions",
        ["store_id"],
        unique=False,
    )


def downgrade() -> None:
    # Remove store_id columns
    op.drop_index(op.f("ix_query_suggestions_store_id"), table_name="query_suggestions")
    op.drop_column("query_suggestions", "store_id")

    op.drop_index(op.f("ix_search_analytics_store_id"), table_name="search_analytics")
    op.drop_column("search_analytics", "store_id")

    op.drop_index(op.f("ix_products_store_id"), table_name="products")
    op.drop_column("products", "store_id")

    # Drop store_settings table
    op.drop_index(op.f("ix_store_settings_id"), table_name="store_settings")
    op.drop_index(op.f("ix_store_settings_store_id"), table_name="store_settings")
    op.drop_table("store_settings")

    # Drop store_registry table
    op.drop_index(op.f("ix_store_registry_id"), table_name="store_registry")
    op.drop_index(op.f("ix_store_registry_store_id"), table_name="store_registry")
    op.drop_table("store_registry")
