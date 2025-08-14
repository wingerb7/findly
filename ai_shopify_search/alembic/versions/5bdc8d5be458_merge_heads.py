"""merge_heads

Revision ID: 5bdc8d5be458
Revises: add_multi_store_support, create_store_schema
Create Date: 2025-08-05 21:34:24.612493

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "5bdc8d5be458"
down_revision: Union[str, Sequence[str], None] = (
    "add_multi_store_support",
    "create_store_schema",
)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
