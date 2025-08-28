"""Add 2FA to user route

Revision ID: 2e6c29143fc0
Revises: a5d9c67e0ca5
Create Date: 2025-08-25 20:36:28.381713

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2e6c29143fc0'
down_revision: Union[str, Sequence[str], None] = 'a5d9c67e0ca5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "users",
        sa.Column("is_email_verified", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.add_column(
        "users",
        sa.Column("email_verification_sent_at", sa.TIMESTAMP(timezone=True), nullable=True),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("users", "email_verification_sent_at")
    op.drop_column("users", "is_email_verified")
