"""Add IVFFlat index on products.combined_embedding_vector

Revision ID: add_vector_index_products_combined
Revises: 98452a6005c7
Create Date: 2025-08-14 17:00:00.000000
"""

from alembic import op

# revision identifiers, used by Alembic.
revision = "add_vector_index_products_combined"
down_revision = "98452a6005c7"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Ensure pgvector is available
    op.execute("CREATE EXTENSION IF NOT EXISTS vector;")
    # Create IVFFlat index if not exists (safeguard)
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_indexes WHERE indexname = 'ix_products_combined_embedding_vector_ivf'
            ) THEN
                CREATE INDEX ix_products_combined_embedding_vector_ivf
                ON products USING ivfflat (combined_embedding_vector vector_cosine_ops)
                WITH (lists = 100);
            END IF;
        END$$;
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP INDEX IF EXISTS ix_products_combined_embedding_vector_ivf;"
    )


