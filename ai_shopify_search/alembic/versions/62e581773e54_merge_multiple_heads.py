"""merge multiple heads

Revision ID: 62e581773e54
Revises: 7e0e09f9c131, add_image_url_001, rich_product_indexes_001
Create Date: 2025-08-06 12:43:54.969377

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "62e581773e54"
down_revision: Union[str, Sequence[str], None] = (
    "7e0e09f9c131",
    "add_image_url_001",
    "rich_product_indexes_001",
)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
