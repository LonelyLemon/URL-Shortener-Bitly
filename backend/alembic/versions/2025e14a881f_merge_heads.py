"""merge heads

Revision ID: 2025e14a881f
Revises: 2e6c29143fc0, 6d421591f2e6
Create Date: 2025-08-27 14:45:21.101863

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2025e14a881f'
down_revision: Union[str, Sequence[str], None] = ('2e6c29143fc0', '6d421591f2e6')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
